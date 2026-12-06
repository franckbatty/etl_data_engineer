
# ============================================================
# IMPORTATION DES MODULES
# ============================================================

import pandas as pd
from unittest.mock import patch, MagicMock

from etl.load import load_data


# ============================================================
# CONFIGURATION SIMULÉE POUR LES TESTS
# ============================================================

# Création d'une fausse configuration PostgreSQL.
# Aucune véritable connexion à la base de données ne sera établie.

MOCK_CONFIG = {
    "postgresql": {
        "host": "localhost",
        "port": 5432,
        "database_name": "test_db",
        "username": "test_user",
        "password": "test_password"
    },

    # Requête SQL simulée pour la création du schéma.
    "schema_create_PSQL": "CREATE SCHEMA IF NOT EXISTS etl_dw;"
}


# ============================================================
# TEST 1 : CHARGEMENT RÉUSSI DES DONNÉES
# ============================================================

@patch("etl.load.load_config")
@patch("etl.load.psycopg2.connect")
def test_load_data_success(mock_connect, mock_load_config):

    # Configuration simulée.
    mock_load_config.return_value = MOCK_CONFIG

    # Création d'un faux curseur PostgreSQL.
    mock_cursor = MagicMock()

    # Création d'une fausse connexion PostgreSQL.
    mock_conn = MagicMock()
    mock_conn.cursor.return_value = mock_cursor

    # Configuration de la connexion simulée.
    mock_connect.return_value = mock_conn

    # Création d'un DataFrame de test.
    df = pd.DataFrame({
        "id_client": [1, 2],
        "prenom": ["Paul", "Marie"]
    })

    # Exécution de la fonction de chargement.
    load_data(
        df,
        "CREATE TABLE IF NOT EXISTS clients (id_client INTEGER, prenom VARCHAR(100))",
        "INSERT INTO clients VALUES (%s, %s)"
    )

    # Vérification du chargement de la configuration.
    mock_load_config.assert_called_once()

    # Vérification de la connexion PostgreSQL.
    mock_connect.assert_called_once()

    # Vérification de l'exécution des requêtes SQL.
    # 1 requête pour le schéma, 1 pour la table et 2 insertions.
    assert mock_cursor.execute.call_count == 4

    # Vérification de la validation de la transaction.
    mock_conn.commit.assert_called_once()

    # Vérification de la fermeture des ressources.
    mock_cursor.close.assert_called_once()
    mock_conn.close.assert_called_once()


# ============================================================
# TEST 2 : ANNULATION DE LA TRANSACTION EN CAS D'ERREUR
# ============================================================

@patch("etl.load.load_config")
@patch("etl.load.psycopg2.connect")
def test_load_data_rollback(mock_connect, mock_load_config):

    # Configuration simulée.
    mock_load_config.return_value = MOCK_CONFIG

    # Création d'un faux curseur PostgreSQL.
    mock_cursor = MagicMock()

    # Simulation d'une erreur lors de la troisième requête SQL.
    # Les deux premières requêtes réussissent :
    # - création du schéma ;
    # - création de la table.
    # La troisième requête, correspondant à la première insertion,
    # déclenche une exception.
    mock_cursor.execute.side_effect = [
        None,
        None,
        Exception("Erreur simulée lors de l'insertion")
    ]

    # Création d'une fausse connexion PostgreSQL.
    mock_conn = MagicMock()
    mock_conn.cursor.return_value = mock_cursor

    # Configuration de la connexion simulée.
    mock_connect.return_value = mock_conn

    # Création d'un DataFrame de test.
    df = pd.DataFrame({
        "id_client": [1, 2],
        "prenom": ["Paul", "Marie"]
    })

    # Exécution de la fonction de chargement.
    # L'erreur doit être interceptée et transformée en RuntimeError.
    try:
        load_data(
            df,
            "CREATE TABLE clients (id_client INTEGER, prenom VARCHAR(100))",
            "INSERT INTO clients VALUES (%s, %s)"
        )

    except RuntimeError as e:

        # Vérification du message d'erreur.
        assert "Erreur lors du chargement des données" in str(e)

    else:

        # Si aucune erreur n'est déclenchée, le test échoue.
        assert False, "Une RuntimeError était attendue"

    # Vérification du chargement de la configuration.
    mock_load_config.assert_called_once()

    # Vérification de l'annulation de la transaction.
    mock_conn.rollback.assert_called_once()

    # Vérification que la transaction n'a pas été validée.
    mock_conn.commit.assert_not_called()

    # Vérification de la fermeture des ressources.
    mock_cursor.close.assert_called_once()
    mock_conn.close.assert_called_once()
