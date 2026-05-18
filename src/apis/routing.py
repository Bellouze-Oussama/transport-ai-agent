# src/apis/routing.py
import requests
import os
from typing import Dict
from dotenv import load_dotenv

load_dotenv()

class RoutingClient:
    """Client pour calculer des itinéraires réels (OpenRouteService)"""
    
    BASE_URL = "https://api.openrouteservice.org/v2/directions/driving-car"
    
    def __init__(self):
        self.api_key = os.getenv("OPENROUTESERVICE_API_KEY", "")
        print(f"[DEBUG] Clé ORS: {'TROUVEE (' + str(len(self.api_key)) + ' caractères)' if self.api_key else 'MANQUANTE'}")
        self.disponible = bool(self.api_key)
        
        if not self.disponible:
            print("⚠️ OpenRouteService: Clé API manquante. Le routing sera limité.")
    
    def calculer_itineraire(self, start_lat: float, start_lon: float, 
                           end_lat: float, end_lon: float) -> Dict:
        """
        Calcule l'itinéraire entre deux points GPS
        """
        if not self.disponible:
            return self._calculer_simulation(start_lat, start_lon, end_lat, end_lon)
        
        try:
            params = {
                "api_key": self.api_key,
                "start": f"{start_lon},{start_lat}",
                "end": f"{end_lon},{end_lat}"
            }
            
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            
            print(f"[DEBUG] Status code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                
                if "features" in data and data["features"]:
                    feature = data["features"][0]
                    props = feature.get("properties", {})
                    segments = props.get("segments", [])
                    
                    if segments:
                        segment = segments[0]
                        distance_km = segment.get("distance", 0) / 1000
                        duree_min = segment.get("duration", 0) / 60
                        
                        return {
                            "success": True,
                            "distance_km": round(distance_km, 1),
                            "duree_min": round(duree_min),
                            "duree_texte": self._formater_duree(duree_min),
                            "via": f"{start_lat},{start_lon} → {end_lat},{end_lon}"
                        }
                else:
                    print(f"[DEBUG] Pas de features dans la réponse")
                    return self._calculer_simulation(start_lat, start_lon, end_lat, end_lon)
            
            return {"success": False, "error": f"Erreur API: {response.status_code}"}
            
        except Exception as e:
            print(f"[DEBUG] Exception: {e}")
            return self._calculer_simulation(start_lat, start_lon, end_lat, end_lon)
    
    def _calculer_simulation(self, start_lat, start_lon, end_lat, end_lon):
        """Calcul approximatif si l'API n'est pas disponible"""
        from math import radians, sin, cos, sqrt, atan2
        
        R = 6371
        lat1, lon1 = radians(start_lat), radians(start_lon)
        lat2, lon2 = radians(end_lat), radians(end_lon)
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        distance_km = R * c
        
        distance_route = round(distance_km * 1.3, 1)
        duree_min = round(distance_route / 80 * 60)
        
        return {
            "success": True,
            "distance_km": distance_route,
            "duree_min": duree_min,
            "duree_texte": self._formater_duree(duree_min),
            "simulation": True,
            "via": f"{start_lat},{start_lon} → {end_lat},{end_lon}"
        }
    
    def _formater_duree(self, minutes: int) -> str:
        """Formate la durée en heures et minutes"""
        heures = minutes // 60
        mins = minutes % 60
        if heures > 0:
            return f"{int(heures)}h{int(mins):02d}"  # ← Correction ici
        return f"{int(mins)} min"  # ← Correction ici
    
    def calculer_itineraire_entre_villes(self, ville_depart: str, ville_arrivee: str,
                                         lat_dep: float, lon_dep: float,
                                         lat_arr: float, lon_arr: float) -> str:
        resultat = self.calculer_itineraire(lat_dep, lon_dep, lat_arr, lon_arr)
        
        if not resultat.get("success"):
            return f"❌ Impossible de calculer l'itinéraire: {resultat.get('error', 'Inconnu')}"
        
        texte = f"""
🗺️ ITINÉRAIRE {ville_depart} → {ville_arrivee}:
   ├── Distance: {resultat['distance_km']} km
   ├── Durée estimée: {resultat['duree_texte']}
   └── Via: {resultat['via']}
"""
        if resultat.get("simulation"):
            texte += "\n   ⚠️ Estimation approximative (API non configurée)"
        
        return texte
    def get_route_geojson(self, start_lat: float, start_lon: float, 
                      end_lat: float, end_lon: float) -> Dict:
     """
    Récupère la route complète avec tous les points de passage
    Retourne: GeoJSON avec les coordonnées de l'itinéraire
    """
     if not self.disponible:
        return {"success": False, "error": "API non disponible"}
    
     try:
        params = {
            "api_key": self.api_key,
            "start": f"{start_lon},{start_lat}",
            "end": f"{end_lon},{end_lat}"
        }
        
        response = requests.get(self.BASE_URL, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            return {
                "success": True,
                "geojson": data,
                "coordinates": self._extract_coordinates(data)
            }
        return {"success": False, "error": f"Erreur: {response.status_code}"}
        
     except Exception as e:
        return {"success": False, "error": str(e)}

    def _extract_coordinates(self, data: Dict) -> List[tuple]:
     """Extrait les coordonnées de la route pour traçage"""
     coords = []
     try:
        features = data.get("features", [])
        if features:
            geometry = features[0].get("geometry", {})
            coordinates = geometry.get("coordinates", [])
            # Convertir (lon, lat) en (lat, lon) pour Folium
            coords = [(lat, lon) for lon, lat in coordinates]
     except Exception as e:
        print(f"Erreur extraction coordonnées: {e}")
     return coords

    def check_incidents_on_route(self, start_lat, start_lon, end_lat, end_lon) -> List[Dict]:
     """
    Vérifie les incidents (bouchons, accidents) sur le trajet
    Utilise TomTom Traffic API
     """
    # À implémenter avec API TomTom
     incidents = []
    
    # Simulation pour l'instant
     import random
     if random.random() < 0.3:  # 30% de chance d'incident
        incidents.append({
            "type": "bouchon",
            "location": "A6 - hauteur Fontainebleau",
            "delay_minutes": 25,
            "description": "Ralentissement sur 5km"
        })
    
     return incidents


if __name__ == "__main__":
    routing = RoutingClient()
    print(routing.calculer_itineraire_entre_villes("Paris", "Lyon", 48.8566, 2.3522, 45.7640, 4.8357))