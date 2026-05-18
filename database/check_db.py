# database/check_db.py
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'erp.db')

def check():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("📋 TABLEAU DE BORD - LIVRAISONS\n")
    print("-" * 80)
    print(f"{'ID':<10} {'Chauffeur':<15} {'Départ':<12} {'Destination':<12} {'Statut':<12} {'Température':<12}")
    print("-" * 80)
    
    cursor.execute('''
        SELECT l.id, c.nom, l.depart, l.destination, l.statut, l.temperature_actuelle
        FROM livraisons l
        JOIN chauffeurs c ON l.chauffeur_id = c.id
    ''')
    
    for row in cursor.fetchall():
        print(f"{row[0]:<10} {row[1]:<15} {row[2]:<12} {row[3]:<12} {row[4]:<12} {row[5]:<10}°C")
    
    conn.close()

if __name__ == "__main__":
    check()