# src/apis/geocoding.py
import requests
from typing import Dict, Optional, Tuple

class GeocodingClient:
    """Client pour convertir adresse ↔ coordonnées GPS (Nominatim - gratuit)"""
    
    BASE_URL = "https://nominatim.openstreetmap.org/search"
    REVERSE_URL = "https://nominatim.openstreetmap.org/reverse"
    
    def __init__(self):
        self.headers = {
            "User-Agent": "TransportAIAgent/1.0"
        }
    
    def adresse_to_coords(self, adresse: str) -> Optional[Dict]:
        """
        Convertit une adresse/ville en coordonnées GPS
        
        Args:
            adresse: Nom de ville ou adresse (ex: "Paris", "15 rue de la Paix, Paris")
        
        Returns:
            Dict avec latitude, longitude, nom complet
        """
        try:
            params = {
                "q": adresse,
                "format": "json",
                "limit": 1
            }
            
            response = requests.get(
                self.BASE_URL, 
                params=params, 
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data:
                    return {
                        "latitude": float(data[0]["lat"]),
                        "longitude": float(data[0]["lon"]),
                        "display_name": data[0]["display_name"],
                        "success": True
                    }
            
            return {"success": False, "error": "Adresse non trouvée"}
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def coords_to_adresse(self, latitude: float, longitude: float) -> str:
        """
        Convertit des coordonnées GPS en adresse
        
        Args:
            latitude: Latitude GPS
            longitude: Longitude GPS
        
        Returns:
            Adresse formatée
        """
        try:
            params = {
                "lat": latitude,
                "lon": longitude,
                "format": "json"
            }
            
            response = requests.get(
                self.REVERSE_URL,
                params=params,
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("display_name", "Adresse non trouvée")
            
            return "Adresse non trouvée"
            
        except Exception as e:
            return f"Erreur: {str(e)}"
    
    def get_ville_principale(self, latitude: float, longitude: float) -> str:
        """Récupère le nom de la ville principale à partir de coordonnées"""
        adresse = self.coords_to_adresse(latitude, longitude)
        # Extraction simplifiée - prend le premier élément
        if "," in adresse:
            return adresse.split(",")[0]
        return adresse


# Test
if __name__ == "__main__":
    geo = GeocodingClient()
    
    print("🔍 Test Geocoding:")
    result = geo.adresse_to_coords("Paris")
    if result and result.get("success"):
        print(f"   Paris → ({result['latitude']}, {result['longitude']})")
    
    print("\n🔍 Test Reverse Geocoding:")
    adresse = geo.coords_to_adresse(48.8566, 2.3522)
    print(f"   (48.8566, 2.3522) → {adresse[:50]}...")