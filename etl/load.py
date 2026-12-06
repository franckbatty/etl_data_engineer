
# ============================================================
# IMPORTATION DES MODULES
# ============================================================

import psycopg2
import yaml
from pathlib import Path


'''
- Le module psycopg2 est un adaptateur PostgreSQL pour Python.
  Il permet de se connecter à une base de données PostgreSQL
  et d'exécuter des requêtes SQL.

- Le module yaml permet de lire et de manipuler les fichiers
  de configuration au format YAML.

- Le module pathlib permet de manipuler les chemins d'accès
  aux fichiers de manière fiable et indépendante du système.
'''


# ============================================================
# CONFIGURATION DU CHEMIN DU FICHIER YAML
# ============================================================

# Récupération du chemin absolu du dossier racine du projet.
CONFIG_PATH = Path(__file__).resolve().parents[1] / "config.yaml"


# ============================================================
# FONCTION DE CHARGEMENT DE LA CONFIGURATION YAML
# ============================================================

def load_config():

    '''
    Cette fonction permet de charger les paramètres de
    configuration contenus dans le fichier config.yaml.

    Retour :
        dict : dictionnaire contenant les paramètres de
               connexion PostgreSQL et les commandes SQL.
    '''

    # Ouverture du fichier config.yaml en mode lecture.
    with open(CONFIG_PATH, 'r', encoding='utf-8') as file:

        # Lecture du contenu YAML et conversion en dictionnaire Python.
        config_data = yaml.safe_load(file)

    # Retour du dictionnaire de configuration.
    return config_data


'''
Cette fonction permet de charger les données d'un DataFrame
Pandas dans une base de données PostgreSQL.

Paramètres :
    df : DataFrame contenant les données à charger.
    create_PSQL : commande SQL permettant de créer la table.
    insert_PSQL : commande SQL permettant d'insérer les données.

Retour :
    None : la fonction ne retourne pas de valeur.
'''


# ============================================================
# FONCTION DE CHARGEMENT DES DONNÉES (LOAD)
# ============================================================

def load_data(df, create_PSQL: str, insert_PSQL: str) -> None:

    # --------------------------------------------------------
    # 1. CHARGEMENT DE LA CONFIGURATION
    # --------------------------------------------------------

    # Chargement du fichier YAML au moment de l'exécution.
    # Cela évite de rechercher config.yaml dès l'importation
    # du module, notamment lors de l'exécution des tests.
    config_data = load_config()

    # Récupération des paramètres de connexion PostgreSQL.
    postgres_config = config_data['postgresql']


    # --------------------------------------------------------
    # 2. CONNEXION À LA BASE DE DONNÉES POSTGRESQL
    # --------------------------------------------------------

    # Initialisation des objets de connexion et du curseur.
    # Ces variables permettent de fermer proprement les
    # ressources, même si une erreur survient.
    conn = None
    cursor = None

    try:

        # Établissement de la connexion à PostgreSQL.
        conn = psycopg2.connect(
            host=postgres_config['host'],
            port=postgres_config['port'],
            dbname=postgres_config['database_name'],
            user=postgres_config['username'],
            password=postgres_config['password']
        )

        # Création d'un curseur pour exécuter les commandes SQL.
        cursor = conn.cursor()


        # ----------------------------------------------------
        # 3. CRÉATION DU SCHÉMA POSTGRESQL
        # ----------------------------------------------------

        # Création du schéma s'il n'existe pas encore.
        cursor.execute(config_data['schema_create_PSQL'])


        # ----------------------------------------------------
        # 4. CRÉATION DE LA TABLE
        # ----------------------------------------------------

        # Exécution de la commande SQL de création de la table.
        cursor.execute(create_PSQL)


        # ----------------------------------------------------
        # 5. INSERTION DES DONNÉES
        # ----------------------------------------------------

        # Parcours de chaque ligne du DataFrame sans récupérer
        # l'index, afin de transmettre uniquement les valeurs.
        for row in df.itertuples(index=False, name=None):

            # Insertion des valeurs dans PostgreSQL.
            # Les paramètres SQL sont transmis séparément
            # pour éviter de construire manuellement la requête.
            cursor.execute(insert_PSQL, row)


        # ----------------------------------------------------
        # 6. VALIDATION DE LA TRANSACTION
        # ----------------------------------------------------

        # Validation de la création du schéma, de la table
        # et de l'insertion des données.
        conn.commit()

        # Affichage du nombre de lignes chargées.
        print(
            f"{len(df)} lignes chargées avec succès "
            f"dans la table PostgreSQL."
        )


    except Exception as e:

        # Annulation de toutes les opérations en cas d'erreur.
        # Cela permet de préserver la cohérence des données.
        if conn is not None:
            conn.rollback()

        # Propagation de l'erreur sous forme de RuntimeError.
        raise RuntimeError(
            f"Erreur lors du chargement des données : {e}"
        ) from e


    finally:

        # ----------------------------------------------------
        # 7. FERMETURE DES RESSOURCES
        # ----------------------------------------------------

        # Fermeture du curseur s'il a été créé.
        if cursor is not None:
            cursor.close()

        # Fermeture de la connexion si elle a été établie.
        if conn is not None:
            conn.close()
