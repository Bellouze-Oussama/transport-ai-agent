# src/db_client.py - Version thread-safe
import sqlite3
import os
import threading
from datetime import datetime
from typing import Dict, List, Optional

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'erp.db')

class DatabaseClient:
    """Client thread-safe pour SQLite"""
    
    _local = threading.local()  # Stockage par thread
    
    def __init__(self):
        pass
    
    def _get_connection(self):
        """Récupère une connexion SQLite pour le thread courant"""
        if not hasattr(self._local, 'conn') or self._local.conn is None:
            self._local.conn = sqlite3.connect(DB_PATH)
            self._local.conn.row_factory = sqlite3.Row
        return self._local.conn
    
    def _get_cursor(self):
        """Récupère un curseur pour le thread courant"""
        conn = self._get_connection()
        return conn.cursor()
    
    def close(self):
        """Ferme la connexion du thread courant"""
        if hasattr(self._local, 'conn') and self._local.conn:
            self._local.conn.close()
            self._local.conn = None
    
    # ==================== LECTURE (GET) ====================
    
    def get_livraison(self, livraison_id: str) -> Optional[Dict]:
        cursor = self._get_cursor()
        cursor.execute('''
            SELECT l.*, c.nom as chauffeur_nom, c.prenom as chauffeur_prenom, 
                   c.telephone as chauffeur_tel, c.vehicule_immat
            FROM livraisons l
            LEFT JOIN chauffeurs c ON l.chauffeur_id = c.id
            WHERE l.id = ?
        ''', (livraison_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_all_livraisons(self) -> List[Dict]:
        cursor = self._get_cursor()
        cursor.execute('''
            SELECT l.id, l.depart, l.destination, l.statut, l.produit_type,
                   l.heure_prevue, l.temperature_actuelle, c.nom as chauffeur_nom
            FROM livraisons l
            LEFT JOIN chauffeurs c ON l.chauffeur_id = c.id
            ORDER BY l.heure_prevue
        ''')
        return [dict(row) for row in cursor.fetchall()]
    
    def get_livraisons_par_statut(self, statut: str) -> List[Dict]:
        cursor = self._get_cursor()
        cursor.execute('''
            SELECT l.*, c.nom as chauffeur_nom
            FROM livraisons l
            LEFT JOIN chauffeurs c ON l.chauffeur_id = c.id
            WHERE l.statut = ?
        ''', (statut,))
        return [dict(row) for row in cursor.fetchall()]
    
    def get_chauffeur(self, chauffeur_id: str) -> Optional[Dict]:
        cursor = self._get_cursor()
        cursor.execute('SELECT * FROM chauffeurs WHERE id = ?', (chauffeur_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_chauffeur_par_livraison(self, livraison_id: str) -> Optional[Dict]:
        cursor = self._get_cursor()
        cursor.execute('''
            SELECT c.* FROM chauffeurs c
            JOIN livraisons l ON c.id = l.chauffeur_id
            WHERE l.id = ?
        ''', (livraison_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_position_gps(self, chauffeur_id: str) -> Optional[Dict]:
        cursor = self._get_cursor()
        cursor.execute('''
            SELECT latitude, longitude, vitesse, derniere_mise_a_jour
            FROM positions_gps
            WHERE chauffeur_id = ?
            ORDER BY derniere_mise_a_jour DESC
            LIMIT 1
        ''', (chauffeur_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_ville_coords(self, nom_ville: str) -> Optional[Dict]:
        cursor = self._get_cursor()
        cursor.execute('SELECT * FROM villes WHERE nom = ?', (nom_ville,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    # ==================== ÉCRITURE (UPDATE/INSERT) ====================
    
    def update_livraison_statut(self, livraison_id: str, nouveau_statut: str, raison: str = "") -> bool:
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE livraisons 
                SET statut = ?
                WHERE id = ?
            ''', (nouveau_statut, livraison_id))
            conn.commit()
            self.log_action("update_statut", livraison_id, f"Nouveau statut: {nouveau_statut}")
            return True
        except Exception as e:
            print(f"❌ Erreur mise à jour: {e}")
            return False
    
    def update_temperature(self, livraison_id: str, temperature: float) -> bool:
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE livraisons 
                SET temperature_actuelle = ?
                WHERE id = ?
            ''', (temperature, livraison_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"❌ Erreur mise à jour température: {e}")
            return False
    
    def update_position_gps(self, chauffeur_id: str, latitude: float, longitude: float, vitesse: float = 0) -> bool:
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO positions_gps (chauffeur_id, latitude, longitude, vitesse, derniere_mise_a_jour)
                VALUES (?, ?, ?, ?, ?)
            ''', (chauffeur_id, latitude, longitude, vitesse, datetime.now().isoformat()))
            conn.commit()
            return True
        except Exception as e:
            print(f"❌ Erreur mise à jour GPS: {e}")
            return False
    
    def log_action(self, action: str, livraison_id: str, resultat: str, duree_ms: int = 0):
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO historique_agent (timestamp, action, livraison_id, resultat, duree_ms)
                VALUES (?, ?, ?, ?, ?)
            ''', (datetime.now().isoformat(), action, livraison_id, resultat, duree_ms))
            conn.commit()
        except Exception as e:
            print(f"⚠️ Erreur log: {e}")
    
    def get_historique(self, limit: int = 10) -> List[Dict]:
        cursor = self._get_cursor()
        cursor.execute('''
            SELECT * FROM historique_agent
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))
        return [dict(row) for row in cursor.fetchall()]
    
    # ==================== ANALYSE ====================
    
    def get_alertes_temperature(self) -> List[Dict]:
        cursor = self._get_cursor()
        cursor.execute('''
            SELECT id, depart, destination, produit_type, temperature_requise, temperature_actuelle
            FROM livraisons
            WHERE ABS(temperature_actuelle - temperature_requise) > 2
            AND statut NOT IN ('livree', 'annulee')
        ''')
        return [dict(row) for row in cursor.fetchall()]
    
    def get_livraisons_retard(self) -> List[Dict]:
        cursor = self._get_cursor()
        cursor.execute('''
            SELECT id, depart, destination, statut, heure_prevue
            FROM livraisons
            WHERE statut = 'en_retard'
        ''')
        return [dict(row) for row in cursor.fetchall()]
    
    def get_stats(self) -> Dict:
        cursor = self._get_cursor()
        
        cursor.execute("SELECT COUNT(*) FROM livraisons")
        total = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM livraisons WHERE statut = 'en_retard'")
        en_retard = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM livraisons WHERE statut = 'en_cours'")
        en_cours = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM livraisons WHERE statut = 'livree'")
        livrees = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM chauffeurs WHERE statut = 'en_route'")
        chauffeurs_en_route = cursor.fetchone()[0]
        
        return {
            "total_livraisons": total,
            "en_retard": en_retard,
            "en_cours": en_cours,
            "livrees": livrees,
            "chauffeurs_en_route": chauffeurs_en_route
        }


# Test
if __name__ == "__main__":
    db = DatabaseClient()
    print("📊 STATISTIQUES:")
    stats = db.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    db.close()