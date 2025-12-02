from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Permet les requêtes cross-origin

# Configuration de la base de données
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  # Modifiez selon votre configuration
    'password': '',  # Modifiez selon votre configuration
    'database': 'validation'
}

def get_db_connection():
    """Crée et retourne une connexion à la base de données"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Erreur lors de la connexion à MySQL: {e}")
        return None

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

def convert_date(date_str):
    """Convertit une date du format DD/MM/YYYY vers YYYY-MM-DD pour MySQL"""
    try:
        date_obj = datetime.strptime(date_str, '%d/%m/%Y')
        return date_obj.strftime('%Y-%m-%d')
    except ValueError as e:
        raise ValueError(f"Format de date invalide: {date_str}. Format attendu: DD/MM/YYYY")

@app.route('/api/conge', methods=['POST'])
def create_conge():
    """Endpoint pour créer un ou plusieurs congés"""
    try:
        data = request.get_json()
        
        # Vérifier que les données sont présentes
        if not data:
            return jsonify({'error': 'Aucune donnée fournie'}), 400
        
        # S'assurer que data est une liste
        if not isinstance(data, list):
            data = [data]
        
        connection = get_db_connection()
        if not connection:
            return jsonify({'error': 'Erreur de connexion à la base de données'}), 500
        
        cursor = connection.cursor()
        
        # Créer la table si elle n'existe pas
        create_table_if_not_exists(cursor)
        
        # Préparer la requête d'insertion
        insert_query = """
        INSERT INTO conge (nom, prenom, date_debut, date_fin)
        VALUES (%s, %s, %s, %s)
        """
        
        inserted_ids = []
        errors = []
        
        # Insérer chaque enregistrement
        for idx, record in enumerate(data):
            try:
                # Vérifier les champs requis
                if 'nom' not in record or 'prenom' not in record or 'date debut' not in record or 'date fin' not in record:
                    errors.append(f"Enregistrement {idx + 1}: Champs manquants (nom, prenom, date debut, date fin requis)")
                    continue
                
                nom = record.get('nom')
                prenom = record.get('prenom')
                date_debut = convert_date(record.get('date debut'))
                date_fin = convert_date(record.get('date fin'))
                
                values = (nom, prenom, date_debut, date_fin)
                cursor.execute(insert_query, values)
                inserted_ids.append(cursor.lastrowid)
                
            except ValueError as e:
                errors.append(f"Enregistrement {idx + 1}: {str(e)}")
            except Exception as e:
                errors.append(f"Enregistrement {idx + 1}: {str(e)}")
        
        # Valider les changements
        connection.commit()
        cursor.close()
        connection.close()
        
        if errors and not inserted_ids:
            return jsonify({'error': 'Aucun enregistrement inséré', 'details': errors}), 400
        
        response = {
            'message': f'{len(inserted_ids)} enregistrement(s) inséré(s) avec succès',
            'inserted_ids': inserted_ids
        }
        
        if errors:
            response['warnings'] = errors
        
        return jsonify(response), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/conge', methods=['GET'])
def get_all_conge():
    """Endpoint pour récupérer tous les congés"""
    try:
        connection = get_db_connection()
        if not connection:
            return jsonify({'error': 'Erreur de connexion à la base de données'}), 500
        
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM conge ORDER BY created_at DESC")
        results = cursor.fetchall()
        
        # Convertir les dates en format français
        for result in results:
            if result.get('date_debut'):
                result['date_debut'] = result['date_debut'].strftime('%d/%m/%Y') if isinstance(result['date_debut'], datetime) else result['date_debut']
            if result.get('date_fin'):
                result['date_fin'] = result['date_fin'].strftime('%d/%m/%Y') if isinstance(result['date_fin'], datetime) else result['date_fin']
            if result.get('created_at'):
                result['created_at'] = result['created_at'].strftime('%Y-%m-%d %H:%M:%S') if isinstance(result['created_at'], datetime) else result['created_at']
        
        cursor.close()
        connection.close()
        
        return jsonify(results), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/conge/<int:conge_id>', methods=['GET'])
def get_conge_by_id(conge_id):
    """Endpoint pour récupérer un congé par son ID"""
    try:
        connection = get_db_connection()
        if not connection:
            return jsonify({'error': 'Erreur de connexion à la base de données'}), 500
        
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM conge WHERE id = %s", (conge_id,))
        result = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        if not result:
            return jsonify({'error': 'Congé non trouvé'}), 404
        
        # Convertir les dates en format français
        if result.get('date_debut'):
            result['date_debut'] = result['date_debut'].strftime('%d/%m/%Y') if isinstance(result['date_debut'], datetime) else result['date_debut']
        if result.get('date_fin'):
            result['date_fin'] = result['date_fin'].strftime('%d/%m/%Y') if isinstance(result['date_fin'], datetime) else result['date_fin']
        if result.get('created_at'):
            result['created_at'] = result['created_at'].strftime('%Y-%m-%d %H:%M:%S') if isinstance(result['created_at'], datetime) else result['created_at']
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint de vérification de santé de l'API"""
    return jsonify({'status': 'OK', 'message': 'API est opérationnelle'}), 200

if __name__ == '__main__':
    # Créer la table au démarrage
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor()
        create_table_if_not_exists(cursor)
        cursor.close()
        connection.close()
        print("Table 'conge' vérifiée/créée avec succès")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

