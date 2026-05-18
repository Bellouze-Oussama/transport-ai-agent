# src/apis/meteo_client.py
import requests
from typing import Dict, Optional, Tuple

class MeteoClient:
    """Client pour l'API météo OpenMeteo (gratuit, sans clé)"""
    
    BASE_URL = "https://api.open-meteo.com/v1/forecast"
    
    def __init__(self):
        self.disponible = True
    
    def get_meteo(self, latitude: float, longitude: float) -> Dict:
        """
        Récupère la météo actuelle à une position GPS
        
        Args:
            latitude: Latitude (ex: 48.8566 pour Paris)
            longitude: Longitude (ex: 2.3522 pour Paris)
        
        Returns:
            Dictionnaire avec météo
        """
        try:
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "current_weather": True,
                "timezone": "Europe/Paris"
            }
            
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                weather = data.get("current_weather", {})
                
                return {
                    "success": True,
                    "temperature": weather.get("temperature"),
                    "wind_speed": weather.get("windspeed"),
                    "wind_direction": weather.get("winddirection"),
                    "weather_code": weather.get("weathercode"),
                    "description": self._weather_code_to_text(weather.get("weathercode"))
                }
            else:
                return {"success": False, "error": f"Erreur {response.status_code}"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_meteo_ville(self, ville: str, latitude: float, longitude: float) -> str:
        """
        Version texte pour l'agent
        """
        meteo = self.get_meteo(latitude, longitude)
        
        if not meteo.get("success"):
            return f"❌ Impossible de récupérer la météo pour {ville}: {meteo.get('error', 'Inconnu')}"
        
        temp = meteo.get("temperature")
        vent = meteo.get("wind_speed")
        description = meteo.get("description", "inconnue")
        
        return f"""
🌤️ Météo à {ville}:
   ├── Température: {temp}°C
   ├── Conditions: {description}
   ├── Vent: {vent} km/h
   └── Impact logistique: {self._evaluer_impact_metro(temp, vent, description)}
"""
    
    def get_meteo_trajet(self, depart: str, arrivee: str, 
                         lat_dep: float, lon_dep: float,
                         lat_arr: float, lon_arr: float) -> str:
        """
        Météo pour le point de départ et d'arrivée
        """
        meteo_dep = self.get_meteo(lat_dep, lon_dep)
        meteo_arr = self.get_meteo(lat_arr, lon_arr)
        
        result = f"🌦️ MÉTÉO SUR LE TRAJET {depart} → {arrivee}\n"
        
        if meteo_dep.get("success"):
            result += f"\n📍 {depart}:\n"
            result += f"   ├── Température: {meteo_dep['temperature']}°C\n"
            result += f"   ├── Conditions: {meteo_dep['description']}\n"
            result += f"   └── Vent: {meteo_dep['wind_speed']} km/h\n"
        
        if meteo_arr.get("success"):
            result += f"\n📍 {arrivee}:\n"
            result += f"   ├── Température: {meteo_arr['temperature']}°C\n"
            result += f"   ├── Conditions: {meteo_arr['description']}\n"
            result += f"   └── Vent: {meteo_arr['wind_speed']} km/h\n"
        
        # Alerte si conditions dangereuses
        alertes = []
        if meteo_dep.get("description") in ["Neige", "Brouillard intense"]:
            alertes.append(f"Départ: {meteo_dep['description']}")
        if meteo_arr.get("description") in ["Neige", "Brouillard intense"]:
            alertes.append(f"Arrivée: {meteo_arr['description']}")
        
        if alertes:
            result += f"\n⚠️ ALERTE MÉTÉO: {', '.join(alertes)} - Prudence requise!\n"
        
        return result
    
    def _weather_code_to_text(self, code: int) -> str:
        """Traduit le code météo OpenMeteo en texte"""
        codes = {
            0: "Ciel dégagé",
            1: "Principalement dégagé",
            2: "Partiellement nuageux",
            3: "Nuageux",
            45: "Brouillard",
            48: "Brouillard givrant",
            51: "Bruine légère",
            53: "Bruine modérée",
            55: "Bruine dense",
            56: "Bruine glacée légère",
            57: "Bruine glacée dense",
            61: "Pluie légère",
            63: "Pluie modérée",
            65: "Pluie forte",
            66: "Pluie glacée légère",
            67: "Pluie glacée forte",
            71: "Neige légère",
            73: "Neige modérée",
            75: "Neige forte",
            77: "Grains de neige",
            80: "Averses légères",
            81: "Averses modérées",
            82: "Averses violentes",
            85: "Averses de neige légères",
            86: "Averses de neige fortes",
            95: "Orage",
            96: "Orage avec grêle légère",
            99: "Orage avec grêle forte"
        }
        return codes.get(code, "Inconnue")
    
    def _evaluer_impact_metro(self, temperature: float, vent: float, conditions: str) -> str:
        """Évalue l'impact de la météo sur la livraison"""
        if conditions in ["Neige", "Neige forte"]:
            return "⚠️ RISQUE ÉLEVÉ - Retards probables, équipement spécial requis"
        elif conditions in ["Orage", "Orage avec grêle"]:
            return "⚠️ RISQUE ÉLEVÉ - Conditions dangereuses, reporter si possible"
        elif vent > 70:
            return "⚠️ RISQUE MOYEN - Vent fort, prudence sur autoroute"
        elif conditions in ["Brouillard", "Brouillard givrant"]:
            return "⚠️ RISQUE MOYEN - Visibilité réduite, ralentir"
        elif temperature < -5:
            return "⚠️ ATTENTION - Risque de verglas, chaînes recommandées"
        elif conditions == "Pluie forte":
            return "⚠️ ATTENTION - Pluie intense, distance de sécurité augmentée"
        else:
            return "✅ Conditions normales - Pas d'impact prévu"


# Test
if __name__ == "__main__":
    meteo = MeteoClient()
    
    print("Test météo Paris:")
    print(meteo.get_meteo_ville("Paris", 48.8566, 2.3522))
    
    print("\nTest météo trajet Paris → Lyon:")
    print(meteo.get_meteo_trajet("Paris", "Lyon", 48.8566, 2.3522, 45.7640, 4.8357))