# dashboard.py - Version avec IA pour explication et email
import streamlit as st
import folium
from streamlit_folium import folium_static
from src.apis.routing import RoutingClient
from src.db_client import DatabaseClient
from src.utils.notifications import NotificationService
from src.llm_client import LLMClient
import random
import datetime

st.set_page_config(page_title="Transport AI Agent - Monitoring", layout="wide")

st.title("🚚 Transport AI Agent - Monitoring Temps Réel")

# Initialisation
db = DatabaseClient()
routing = RoutingClient()
notifications = NotificationService()
llm = LLMClient()

# Session state pour stocker les données
if 'selected_incident' not in st.session_state:
    st.session_state.selected_incident = None
if 'email_content' not in st.session_state:
    st.session_state.email_content = ""

# ==================== FONCTIONS ====================

def generate_llm_explanation(incident: dict, livraison: dict) -> str:
    """Génère une explication détaillée de l'incident avec LLM"""
    
    prompt = f"""
Tu es un expert en logistique et transport.

Voici un incident détecté sur une livraison:

Incident:
- Type: {incident.get('type', 'Inconnu')}
- Lieu: {incident.get('location', 'Non spécifié')}
- Description: {incident.get('description', '')}
- Retard estimé: {incident.get('delay_minutes', 0)} minutes

Livraison:
- ID: {livraison.get('id', 'Inconnu')}
- Trajet: {livraison.get('depart', '?')} → {livraison.get('destination', '?')}
- Produit: {livraison.get('produit_type', 'Non spécifié')}

Explique la situation de manière claire et professionnelle:
1. Ce qui s'est passé
2. L'impact sur la livraison
3. Recommandation pour le chauffeur

Réponse courte et précise (max 150 mots):
"""
    
    return llm.generate_simple(prompt)


def generate_email_content(incident: dict, livraison: dict, eta: str) -> str:
    """Génère le contenu d'un email de notification client avec LLM"""
    
    prompt = f"""
Tu es un assistant logistique. Rédige un email professionnel pour informer un client du retard de sa livraison.

Informations:
- Livraison ID: {livraison.get('id', 'Inconnu')}
- Trajet: {livraison.get('depart', '?')} → {livraison.get('destination', '?')}
- Cause du retard: {incident.get('description', 'Incident sur le trajet')}
- Retard estimé: {incident.get('delay_minutes', 0)} minutes
- Nouvelle ETA: {eta}

L'email doit:
- Être courtois et professionnel
- Expliquer la cause du retard
- Donner la nouvelle heure d'arrivée
- S'excuser pour le désagrément

Rédige uniquement le corps de l'email (pas d'objet):
"""
    
    return llm.generate_simple(prompt)


def add_incident_to_map(m: folium.Map, incident: dict, lat: float, lon: float):
    """Ajoute un marqueur d'incident sur la carte"""
    
    # Couleur selon type d'incident
    if incident.get('type') == 'bouchon':
        color = 'orange'
        icon = 'traffic-cone'
    elif incident.get('type') == 'accident':
        color = 'red'
        icon = 'exclamation-triangle'
    else:
        color = 'yellow'
        icon = 'info-circle'
    
    folium.Marker(
        [lat, lon],
        popup=f"""
        <b>{incident.get('type', 'Incident').upper()}</b><br>
        📍 {incident.get('location', 'Non spécifié')}<br>
        ⏰ +{incident.get('delay_minutes', 0)} min<br>
        📝 {incident.get('description', '')[:100]}...
        """,
        icon=folium.Icon(color=color, icon=icon, prefix='fa')
    ).add_to(m)


# ==================== SIDEBAR ====================
st.sidebar.header("📊 Filtres")
statut_filter = st.sidebar.selectbox("Statut", ["Toutes", "en_cours", "en_retard", "planifiee"])
refresh = st.sidebar.button("🔄 Rafraîchir")

# ==================== LISTE DES LIVRAISONS ====================
st.header("📋 Livraisons actives")

livraisons = db.get_all_livraisons()

if statut_filter != "Toutes":
    livraisons = [l for l in livraisons if l['statut'] == statut_filter]

for liv in livraisons:
    with st.expander(f"🚚 {liv['id']} - {liv['depart']} → {liv['destination']} ({liv['statut']})", expanded=True):
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Récupérer les coordonnées
            coords_dep = db.get_ville_coords(liv['depart'])
            coords_arr = db.get_ville_coords(liv['destination'])
            
            if coords_dep and coords_arr:
                # Obtenir la route réelle
                route_result = routing.get_route_geojson(
                    coords_dep['latitude'], coords_dep['longitude'],
                    coords_arr['latitude'], coords_arr['longitude']
                )
                
                # Créer la carte
                map_center = [(coords_dep['latitude'] + coords_arr['latitude'])/2,
                              (coords_dep['longitude'] + coords_arr['longitude'])/2]
                
                m = folium.Map(location=map_center, zoom_start=7)
                
                # Départ
                folium.Marker(
                    [coords_dep['latitude'], coords_dep['longitude']],
                    popup=f"Départ: {liv['depart']}",
                    icon=folium.Icon(color='green', icon='play', prefix='fa')
                ).add_to(m)
                
                # Arrivée
                folium.Marker(
                    [coords_arr['latitude'], coords_arr['longitude']],
                    popup=f"Arrivée: {liv['destination']}",
                    icon=folium.Icon(color='red', icon='flag', prefix='fa')
                ).add_to(m)
                
                # Tracer la route
                if route_result.get('success') and route_result.get('coordinates'):
                    coords = route_result['coordinates']
                    folium.PolyLine(coords, color='blue', weight=4, opacity=0.8).add_to(m)
                
                # Ajouter position chauffeur
                chauffeur = db.get_chauffeur(liv.get('chauffeur_id', ''))
                if chauffeur:
                    pos = db.get_position_gps(chauffeur['id'])
                    if pos:
                        folium.Marker(
                            [pos['latitude'], pos['longitude']],
                            popup=f"🚚 {chauffeur['prenom']} {chauffeur['nom']}\nVitesse: {pos['vitesse']} km/h",
                            icon=folium.Icon(color='blue', icon='truck', prefix='fa')
                        ).add_to(m)
                
                # SIMULATION D'INCIDENT (à remplacer par API réelle)
                # On simule un incident pour LIV-001
                incidents = []
                if liv['id'] == 'LIV-001':
                    incidents = [{
                        "type": "bouchon",
                        "location": "A6 - hauteur Fontainebleau",
                        "delay_minutes": 25,
                        "description": "Bouchon de 5 km suite à un accident entre 2 poids lourds",
                        "lat": 48.4000,
                        "lon": 2.6000
                    }]
                
                # Ajouter les incidents sur la carte
                for inc in incidents:
                    if 'lat' in inc:
                        add_incident_to_map(m, inc, inc['lat'], inc['lon'])
                
                folium_static(m)
                
                # Calculer ETA
                itinerario = routing.calculer_itineraire(
                    coords_dep['latitude'], coords_dep['longitude'],
                    coords_arr['latitude'], coords_arr['longitude']
                )
                
                if itinerario.get('success'):
                    eta = datetime.datetime.now() + datetime.timedelta(hours=itinerario.get('duree_min', 0)/60)
                    st.metric("📏 Distance", f"{itinerario['distance_km']} km")
                    st.metric("⏱️ Durée", itinerario['duree_texte'])
                    st.metric("🕐 Arrivée prévue", eta.strftime("%H:%M"))
        
        with col2:
            # ==================== INCIDENTS ====================
            st.subheader("🚨 Incidents sur le trajet")
            
            # Simulation d'incident (à remplacer par API réelle)
            incidents = []
            if liv['id'] == 'LIV-001':
                incidents = [{
                    "type": "bouchon",
                    "location": "A6 - hauteur Fontainebleau",
                    "delay_minutes": 25,
                    "description": "Bouchon de 5 km suite à un accident",
                    "lat": 48.4000,
                    "lon": 2.6000
                }]
            
            if incidents:
                for inc in incidents:
                    if inc['type'] == 'bouchon':
                        st.error(f"🚗 **Bouchon détecté!**\n📍 {inc['location']}\n⏰ +{inc['delay_minutes']} min")
                    elif inc['type'] == 'accident':
                        st.error(f"🚨 **Accident!**\n📍 {inc['location']}\n⚠️ {inc['description']}")
                    else:
                        st.warning(f"⚠️ {inc['description']}")
                
                # Boutons d'action
                col_btn1, col_btn2 = st.columns(2)
                
                with col_btn1:
                    if st.button(f"📝 Expliquer avec IA", key=f"explain_{liv['id']}"):
                        with st.spinner("IA analyse la situation..."):
                            explanation = generate_llm_explanation(inc, liv)
                            st.session_state[f"explanation_{liv['id']}"] = explanation
                
                with col_btn2:
                    if st.button(f"📧 Notifier client", key=f"notify_{liv['id']}"):
                        eta_str = (datetime.datetime.now() + datetime.timedelta(hours=itinerario.get('duree_min', 0)/60)).strftime("%H:%M")
                        email_content = generate_email_content(inc, liv, eta_str)
                        st.session_state[f"email_content_{liv['id']}"] = email_content
                        st.session_state[f"show_email_{liv['id']}"] = True
                
                # Afficher l'explication LLM si disponible
                if st.session_state.get(f"explanation_{liv['id']}"):
                    with st.expander("💡 Explication IA", expanded=True):
                        st.info(st.session_state[f"explanation_{liv['id']}"])
                        
                        # Bouton pour envoyer explication au chauffeur
                        if st.button("📤 Envoyer l'explication au chauffeur", key=f"send_explain_{liv['id']}"):
                            st.success("Explication envoyée au terminal du chauffeur!")
                
                # Afficher le formulaire d'email si demandé
                if st.session_state.get(f"show_email_{liv['id']}"):
                    with st.expander("📧 Envoyer email au client", expanded=True):
                        email_to = st.text_input("Email du client:", value="client@example.com", key=f"email_to_{liv['id']}")
                        
                        st.text_area("Message (généré par IA):", 
                                    value=st.session_state.get(f"email_content_{liv['id']}", ""),
                                    height=200,
                                    key=f"email_body_{liv['id']}")
                        
                        if st.button("✅ Envoyer l'email", key=f"send_email_{liv['id']}"):
                            with st.spinner("Envoi en cours..."):
                                success = notifications.send_email_alert(
                                    to_email=email_to,
                                    livraison_id=liv['id'],
                                    retard_minutes=inc['delay_minutes'],
                                    cause=inc['description'],
                                    new_eta=eta.strftime("%H:%M")
                                )
                                if success:
                                    st.success(f"✅ Email envoyé à {email_to}")
                                    st.session_state[f"show_email_{liv['id']}"] = False
                                else:
                                    st.error("❌ Erreur lors de l'envoi de l'email")
            else:
                st.success("✅ Aucun incident sur le trajet")

# ==================== STATISTIQUES SIDEBAR ====================
st.sidebar.divider()
st.sidebar.header("📈 Indicateurs")

stats = db.get_stats()
st.sidebar.metric("🚚 Livraisons actives", stats['en_cours'])
st.sidebar.metric("⚠️ En retard", stats['en_retard'], delta="attention" if stats['en_retard'] > 0 else None)
st.sidebar.metric("✅ Livrées", stats['livrees'])