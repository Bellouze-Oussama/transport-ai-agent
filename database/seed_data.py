# database/seed_data.py
import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), 'erp.db')

def create_connection():
    """Créer la connexion à la base"""
    return sqlite3.connect(DB_PATH)

def init_database():
    """Initialiser la base avec les tables"""
    conn = create_connection()
    cursor = conn.cursor()
    
    # Lire et exécuter schema.sql
    with open(os.path.join(os.path.dirname(__file__), 'schema.sql'), 'r', encoding='utf-8') as f:
        cursor.executescript(f.read())
    
    conn.commit()
    print("✅ Tables créées avec succès")
    return conn

def insert_data(conn):
    """Insérer les données de test"""
    cursor = conn.cursor()
    
    # 1. Villes françaises (coordonnées réelles)
    villes = [
        ('Paris', 48.8566, 2.3522, 'Île-de-France', '75000'),
        ('Marseille', 43.2965, 5.3698, 'Provence-Alpes-Côte d\'Azur', '13000'),
        ('Lyon', 45.7640, 4.8357, 'Auvergne-Rhône-Alpes', '69000'),
        ('Toulouse', 43.6047, 1.4442, 'Occitanie', '31000'),
        ('Nice', 43.7102, 7.2620, 'Provence-Alpes-Côte d\'Azur', '06000'),
        ('Nantes', 47.2184, -1.5536, 'Pays de la Loire', '44000'),
        ('Strasbourg', 48.5734, 7.7521, 'Grand Est', '67000'),
        ('Montpellier', 43.6108, 3.8767, 'Occitanie', '34000'),
        ('Bordeaux', 44.8378, -0.5792, 'Nouvelle-Aquitaine', '33000'),
        ('Lille', 50.6292, 3.0573, 'Hauts-de-France', '59000'),
        ('Rennes', 48.1173, -1.6778, 'Bretagne', '35000'),
        ('Reims', 49.2583, 4.0317, 'Grand Est', '51100'),
        ('Saint-Étienne', 45.4397, 4.3872, 'Auvergne-Rhône-Alpes', '42000'),
        ('Toulon', 43.1242, 5.9280, 'Provence-Alpes-Côte d\'Azur', '83000'),
        ('Grenoble', 45.1885, 5.7245, 'Auvergne-Rhône-Alpes', '38000'),
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO villes (nom, latitude, longitude, region, code_postal)
        VALUES (?, ?, ?, ?, ?)
    ''', villes)
    
    # 2. Chauffeurs
    chauffeurs = [
        ('CH-001', 'Dupont', 'Jean', '0612345678', 'en_route', 'AB-123-CD', '2020-01-15'),
        ('CH-002', 'Martin', 'Marie', '0623456789', 'en_route', 'BC-234-DE', '2019-06-20'),
        ('CH-003', 'Bernard', 'Pierre', '0634567890', 'repos', 'CD-345-EF', '2021-03-10'),
        ('CH-004', 'Petit', 'Sophie', '0645678901', 'en_mission', 'DE-456-FG', '2018-11-05'),
        ('CH-005', 'Robert', 'Thomas', '0656789012', 'disponible', 'EF-567-GH', '2022-02-28'),
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO chauffeurs (id, nom, prenom, telephone, statut, vehicule_immat, date_embauche)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', chauffeurs)
    
    # 3. Livraisons
    now = datetime.now()
    livraisons = [
        ('LIV-001', 'CH-001', 'Paris', 'Lyon', 'Électronique', 'en_retard', 
         (now - timedelta(hours=1)).strftime('%H:%M'), None, 20.0, 22.0, 'Amazon', '0145678901'),
        ('LIV-002', 'CH-002', 'Nice', 'Marseille', 'Alimentaire', 'en_cours',
         (now + timedelta(hours=1)).strftime('%H:%M'), None, -5.0, -3.0, 'Carrefour', '0498765432'),
        ('LIV-003', 'CH-003', 'Toulouse', 'Bordeaux', 'Médicaments', 'bloquee',
         (now - timedelta(hours=2)).strftime('%H:%M'), None, 5.0, 6.0, 'Pharmacie Centrale', '0567890123'),
        ('LIV-004', 'CH-004', 'Lyon', 'Paris', 'Textile', 'planifiee',
         (now + timedelta(hours=3)).strftime('%H:%M'), None, 18.0, 18.0, 'Zara', '0145678912'),
        ('LIV-005', 'CH-005', 'Paris', 'Lille', 'Mécanique', 'en_cours',
         (now + timedelta(hours=2)).strftime('%H:%M'), None, 15.0, 16.0, 'Renault', '0321654987'),
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO livraisons 
        (id, chauffeur_id, depart, destination, produit_type, statut, heure_prevue, heure_reelle, temperature_requise, temperature_actuelle, client_nom, client_telephone)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', livraisons)
    
    # 4. Positions GPS
    positions = [
        ('CH-001', 48.5000, 2.6000, 85.0, datetime.now().isoformat()),
        ('CH-002', 43.4500, 5.3000, 95.0, datetime.now().isoformat()),
        ('CH-003', 44.0000, 1.0000, 0.0, datetime.now().isoformat()),
        ('CH-004', 45.7000, 4.8000, 75.0, datetime.now().isoformat()),
        ('CH-005', 48.9000, 2.4000, 105.0, datetime.now().isoformat()),
    ]
    
    cursor.executemany('''
        INSERT INTO positions_gps (chauffeur_id, latitude, longitude, vitesse, derniere_mise_a_jour)
        VALUES (?, ?, ?, ?, ?)
    ''', positions)
    
    conn.commit()
    print("✅ Données insérées avec succès")
    
    # Afficher le résumé
    cursor.execute("SELECT COUNT(*) FROM livraisons")
    nb_livraisons = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM chauffeurs")
    nb_chauffeurs = cursor.fetchone()[0]
    
    print(f"\n📊 Résumé de la base :")
    print(f"   - {nb_livraisons} livraisons")
    print(f"   - {nb_chauffeurs} chauffeurs")
    print(f"   - {len(villes)} villes")

if __name__ == "__main__":
    print("🚚 Initialisation de la base de données ERP Transport")
    print("-" * 50)
    
    conn = init_database()
    insert_data(conn)
    conn.close()
    
    print("\n✅ Base de données prête !")
    print("📁 Fichier : database/erp.db")