"""
Outils de l'agent transport.

Chaque outil est une fonction Python que l'agent peut appeler pour interagir
avec la base SQLite (ERP simule) ou avec des APIs externes (geocoding,
routing, meteo). Le dictionnaire TOOLS en bas de fichier expose ces fonctions
a l'agent ReAct (cf. src/agent.py).
"""
from typing import Dict, Any

from src.db_client import DatabaseClient
from src.apis.geocoding import GeocodingClient
from src.apis.routing import RoutingClient
from src.apis.weather import MeteoClient

# Instances partagees
db = DatabaseClient()
geocoding_client = GeocodingClient()
routing_client = RoutingClient()
meteo_client = MeteoClient()


def get_db():
    return DatabaseClient()


def get_livraison_info(livraison_id: str) -> str:
    """Recupere toutes les informations d'une livraison."""
    liv = db.get_livraison(livraison_id)
    if not liv:
        return f"Livraison {livraison_id} non trouvee"

    return f"""
Livraison: {livraison_id}
   Chauffeur: {liv.get('chauffeur_prenom', '')} {liv.get('chauffeur_nom', '')}
   Trajet: {liv['depart']} -> {liv['destination']}
   Produit: {liv.get('produit_type', 'Non specifie')}
   Statut: {liv['statut']}
   Heure prevue: {liv.get('heure_prevue', 'Non definie')}
   Temperature: {liv.get('temperature_actuelle', 'N/A')}C (requis: {liv.get('temperature_requise', 'N/A')}C)
   Client: {liv.get('client_nom', 'Non specifie')}
"""


def get_all_livraisons() -> str:
    """Liste toutes les livraisons avec leur statut."""
    livraisons = db.get_all_livraisons()
    if not livraisons:
        return "Aucune livraison trouvee"

    lines = ["LISTE DES LIVRAISONS:"]
    for liv in livraisons:
        lines.append(
            f"   {liv['id']}: {liv['depart']} -> {liv['destination']} | "
            f"{liv['statut']} | Chauffeur: {liv.get('chauffeur_nom', 'N/A')}"
        )
    return "\n".join(lines)


def get_chauffeur_position(livraison_id: str) -> str:
    """Recupere la position GPS du chauffeur d'une livraison."""
    liv = db.get_livraison(livraison_id)
    if not liv:
        return f"Livraison {livraison_id} non trouvee"

    chauffeur_id = liv.get("chauffeur_id")
    if not chauffeur_id:
        return f"Aucun chauffeur assigne a {livraison_id}"

    pos = db.get_position_gps(chauffeur_id)
    if not pos:
        return f"Position GPS non disponible pour le chauffeur {chauffeur_id}"

    return f"""
Position du chauffeur {liv.get('chauffeur_prenom', '')} {liv.get('chauffeur_nom', '')}:
   Latitude: {pos['latitude']}
   Longitude: {pos['longitude']}
   Vitesse: {pos['vitesse']} km/h
   Derniere mise a jour: {pos['derniere_mise_a_jour']}
"""


def update_livraison_statut(livraison_id: str, nouveau_statut: str) -> str:
    """Met a jour le statut d'une livraison."""
    statuts_valides = ["planifiee", "en_cours", "en_retard", "bloquee", "livree", "annulee"]
    if nouveau_statut not in statuts_valides:
        return f"Statut invalide. Choisir parmi: {', '.join(statuts_valides)}"

    if db.update_livraison_statut(livraison_id, nouveau_statut):
        return f"Livraison {livraison_id} mise a jour: nouveau statut = {nouveau_statut}"
    return f"Erreur lors de la mise a jour de {livraison_id}"


def get_alertes() -> str:
    """Recupere toutes les alertes actives (temperature, retards)."""
    alertes_temp = db.get_alertes_temperature()
    retards = db.get_livraisons_retard()

    out = ["ALERTES ACTIVES:"]
    if alertes_temp:
        out.append("\nAlertes temperature:")
        for a in alertes_temp:
            out.append(
                f"   - {a['id']}: {a['temperature_actuelle']}C "
                f"(requis: {a['temperature_requise']}C) - {a['produit_type']}"
            )
    else:
        out.append("\nAucune alerte temperature")

    if retards:
        out.append("\nLivraisons en retard:")
        for r in retards:
            out.append(
                f"   - {r['id']}: {r['depart']} -> {r['destination']} "
                f"(prevue: {r['heure_prevue']})"
            )
    else:
        out.append("Aucune livraison en retard")

    return "\n".join(out)


def get_stats() -> str:
    """Statistiques generales de la flotte."""
    stats = db.get_stats()
    return f"""
STATISTIQUES DE LA FLOTTE:
   Total livraisons: {stats['total_livraisons']}
   En cours: {stats['en_cours']}
   En retard: {stats['en_retard']}
   Livrees: {stats['livrees']}
   Chauffeurs en route: {stats['chauffeurs_en_route']}
"""


def get_historique_agent(limit: int = 5) -> str:
    """Historique des dernieres actions de l'agent."""
    historique = db.get_historique(limit)
    if not historique:
        return "Aucun historique trouve"

    lines = ["DERNIERES ACTIONS DE L'AGENT:"]
    for h in historique:
        lines.append(f"   [{h['timestamp'][:19]}] {h['action']} -> {h['resultat'][:50]}")
    return "\n".join(lines)


def analyser_departement(depart: str, destination: str) -> str:
    """Analyse preliminaire d'un trajet (coordonnees, regions)."""
    ville_depart = db.get_ville_coords(depart)
    ville_dest = db.get_ville_coords(destination)

    if not ville_depart:
        return f"Ville de depart '{depart}' non trouvee"
    if not ville_dest:
        return f"Ville de destination '{destination}' non trouvee"

    return f"""
Analyse du trajet {depart} -> {destination}:
   Depart: {depart} (lat: {ville_depart['latitude']}, lon: {ville_depart['longitude']})
   Destination: {destination} (lat: {ville_dest['latitude']}, lon: {ville_dest['longitude']})
   Region depart: {ville_depart.get('region', 'N/A')}
   Region destination: {ville_dest.get('region', 'N/A')}
"""


def get_meteo_livraison(livraison_id: str) -> str:
    """Recupere la meteo sur le trajet d'une livraison."""
    liv = db.get_livraison(livraison_id)
    if not liv:
        return f"Livraison {livraison_id} non trouvee"

    coords_dep = db.get_ville_coords(liv["depart"])
    coords_dest = db.get_ville_coords(liv["destination"])
    if not coords_dep or not coords_dest:
        return f"Coordonnees non trouvees pour {liv['depart']} ou {liv['destination']}"

    return meteo_client.get_meteo_trajet(
        liv["depart"],
        liv["destination"],
        coords_dep["latitude"],
        coords_dep["longitude"],
        coords_dest["latitude"],
        coords_dest["longitude"],
    )


def geocoder_adresse(adresse: str) -> str:
    """Convertit une adresse ou ville en coordonnees GPS."""
    result = geocoding_client.adresse_to_coords(adresse)
    if not result or not result.get("success"):
        return f"Adresse '{adresse}' non trouvee"
    return f"""
Geocodage de '{adresse}':
   Latitude: {result['latitude']}
   Longitude: {result['longitude']}
   Adresse complete: {result['display_name'][:100]}...
"""


def calculer_distance_itineraire(depart: str, arrivee: str) -> str:
    """Calcule distance et duree reelles entre deux villes (OpenRouteService)."""
    coords_dep = geocoding_client.adresse_to_coords(depart)
    coords_arr = geocoding_client.adresse_to_coords(arrivee)

    if not coords_dep.get("success"):
        return f"Ville de depart '{depart}' non trouvee"
    if not coords_arr.get("success"):
        return f"Ville d'arrivee '{arrivee}' non trouvee"

    return routing_client.calculer_itineraire_entre_villes(
        depart,
        arrivee,
        coords_dep["latitude"],
        coords_dep["longitude"],
        coords_arr["latitude"],
        coords_arr["longitude"],
    )


# ============================================================
# Registre des outils exposes a l'agent
# ============================================================

TOOLS: Dict[str, Dict[str, Any]] = {
    "get_livraison_info": {
        "description": "Recupere toutes les informations d'une livraison par son ID",
        "parameters": ["livraison_id"],
        "function": get_livraison_info,
    },
    "get_all_livraisons": {
        "description": "Liste toutes les livraisons avec leur statut actuel",
        "parameters": [],
        "function": get_all_livraisons,
    },
    "get_chauffeur_position": {
        "description": "Recupere la position GPS actuelle du chauffeur d'une livraison",
        "parameters": ["livraison_id"],
        "function": get_chauffeur_position,
    },
    "update_livraison_statut": {
        "description": "Met a jour le statut d'une livraison (livree, en_retard, etc.)",
        "parameters": ["livraison_id", "nouveau_statut"],
        "function": update_livraison_statut,
    },
    "get_alertes": {
        "description": "Recupere toutes les alertes (temperature, retards)",
        "parameters": [],
        "function": get_alertes,
    },
    "get_stats": {
        "description": "Affiche les statistiques generales de la flotte",
        "parameters": [],
        "function": get_stats,
    },
    "get_historique_agent": {
        "description": "Affiche l'historique des actions de l'agent",
        "parameters": ["limit"],
        "function": get_historique_agent,
    },
    "analyser_departement": {
        "description": "Analyse preliminaire d'un trajet entre deux villes",
        "parameters": ["depart", "destination"],
        "function": analyser_departement,
    },
    "get_meteo_livraison": {
        "description": "Recupere la meteo sur le trajet d'une livraison",
        "parameters": ["livraison_id"],
        "function": get_meteo_livraison,
    },
    "geocoder_adresse": {
        "description": "Convertit une adresse ou nom de ville en coordonnees GPS",
        "parameters": ["adresse"],
        "function": geocoder_adresse,
    },
    "calculer_distance_itineraire": {
        "description": "Calcule la distance et la duree reelles d'un trajet entre deux villes",
        "parameters": ["depart", "arrivee"],
        "function": calculer_distance_itineraire,
    },
}


def get_tool_description(tool_name: str) -> str:
    """Retourne la description d'un outil."""
    if tool_name not in TOOLS:
        return f"Outil {tool_name} non trouve"
    tool = TOOLS[tool_name]
    params = ", ".join(tool["parameters"]) if tool["parameters"] else "aucun"
    return f"{tool_name}({params}) : {tool['description']}"


def list_all_tools() -> str:
    """Liste tous les outils disponibles avec leur signature."""
    lines = ["OUTILS DISPONIBLES:"]
    for name, tool in TOOLS.items():
        params = ", ".join(tool["parameters"]) if tool["parameters"] else "aucun"
        lines.append(f"   - {name}({params})")
        lines.append(f"     -> {tool['description']}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(list_all_tools())
    print("\n" + get_stats())
    print("\n" + get_all_livraisons())
    print("\n" + get_livraison_info("LIV-001"))
    print("\n" + get_alertes())
    db.close()
