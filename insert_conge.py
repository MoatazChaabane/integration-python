import json
import mysql.connector
from mysql.connector import Error
from datetime import datetime

# Configuration de la base de données
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  # Modifiez selon votre configuration
    'password': '',  # Modifiez selon votre configuration
    'database': 'validation'
}

def create_table_if_not_exists(cursor):
    """Crée la table conge si elle n'existe pas"""
    create_table_query = """
    CREATE TABLE IF NOT EXISTS conge (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nom VARCHAR(255) NOT NULL,
        prenom VARCHAR(255) NOT NULL,
        date_debut DATE NOT NULL,
        date_fin DATE NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """
    cursor.execute(create_table_query)
    print("Table 'conge' vérifiée/créée avec succès")

def convert_date(date_str):
    """Convertit une date du format DD/MM/YYYY vers YYYY-MM-DD pour MySQL"""
    try:
        date_obj = datetime.strptime(date_str, '%d/%m/%Y')
        return date_obj.strftime('%Y-%m-%d')
    except ValueError as e:
        print(f"Erreur de conversion de date: {e}")
        raise

def insert_conge_data(data):
    """Insère les données de congé dans la base de données"""
    connection = None
    try:
        # Connexion à la base de données
        connection = mysql.connector.connect(**DB_CONFIG)
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Créer la table si elle n'existe pas
            create_table_if_not_exists(cursor)
            
            # Préparer la requête d'insertion
            insert_query = """
            INSERT INTO conge (nom, prenom, date_debut, date_fin)
            VALUES (%s, %s, %s, %s)
            """
            
            # Insérer chaque enregistrement
            for record in data:
                nom = record.get('nom')
                prenom = record.get('prenom')
                date_debut = convert_date(record.get('date debut'))
                date_fin = convert_date(record.get('date fin'))
                
                values = (nom, prenom, date_debut, date_fin)
                cursor.execute(insert_query, values)
                print(f"Données insérées: {nom} {prenom} - {date_debut} à {date_fin}")
            
            # Valider les changements
            connection.commit()
            print(f"\n{len(data)} enregistrement(s) inséré(s) avec succès!")
            
    except Error as e:
        print(f"Erreur lors de la connexion à MySQL: {e}")
        if connection:
            connection.rollback()
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()
            print("Connexion MySQL fermée")

# Données d'exemple
data_json = [
    {
        "nom": "ben ssss",
        "prenom": "malek",
        "date debut": "26/10/2025",
        "date fin": "11/11/2025"
    }
]

if __name__ == "__main__":
    # Vous pouvez recevoir les données de différentes façons:
    # 1. Directement dans le code (comme ci-dessus)
    # 2. Depuis un fichier JSON
    # 3. Depuis une requête HTTP (API)
    
    # Exemple: depuis un fichier JSON
    # with open('data.json', 'r', encoding='utf-8') as f:
    #     data_json = json.load(f)
    
    # Exemple: depuis une requête HTTP (si vous utilisez Flask/FastAPI)
    # data_json = request.json  # Pour Flask
    # data_json = request.json()  # Pour FastAPI
    
    insert_conge_data(data_json)

