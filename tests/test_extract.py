
# Importation de la bibliothèque Pandas pour manipuler les DataFrames
import pandas as pd

# Importation de la fonction d'extraction à tester
from etl.extract import extract_data


# ============================================================
# TEST 1 : Vérifier le bon fonctionnement de l'extraction CSV
# ============================================================

def test_extract_data_success(tmp_path):

    # Création d'un jeu de données fictif sous forme de dictionnaire
    data = {
        "customer_id": [1, 2, 3],
        "first_name": ["Paul", "Marie", "Jean"],
        "email": ["paul@test.com", "marie@test.com", "jean@test.com"]
    }

    # Conversion du dictionnaire en DataFrame Pandas
    df_source = pd.DataFrame(data)

    # Création du chemin vers un fichier CSV temporaire
    # tmp_path est fourni automatiquement par Pytest
    csv_file = tmp_path / "customers.csv"

    # Enregistrement du DataFrame dans le fichier CSV
    # index=False évite d'ajouter une colonne d'index au fichier
    df_source.to_csv(csv_file, index=False)

    # Exécution de la fonction d'extraction
    result = extract_data(
        filepath=csv_file,
        select_cols=["customer_id", "email"],
        rename_cols={
            "customer_id": "id_client"
        }
    )

    # Vérification 1 : le résultat doit être un DataFrame Pandas
    assert isinstance(result, pd.DataFrame)

    # Vérification 2 : les colonnes doivent être correctement sélectionnées et renommées
    assert list(result.columns) == ["id_client", "email"]

    # Vérification 3 : le DataFrame doit contenir trois lignes
    assert len(result) == 3

    # Vérification 4 : les identifiants clients doivent être corrects
    assert result["id_client"].tolist() == [1, 2, 3]


# ============================================================
# TEST 2 : Vérifier le comportement si le fichier CSV est absent
# ============================================================


# ============================================================
# TEST 2 : Vérifier le comportement si le fichier CSV est absent
# ============================================================

def test_extract_data_file_not_found(tmp_path):

    # Définition du chemin vers un fichier CSV inexistant
    csv_file = tmp_path / "fichier_inexistant.csv"

    # Vérification que la fonction déclenche bien FileNotFoundError
    # lorsque le fichier CSV n'existe pas
    try:
        extract_data(
            filepath=csv_file,
            select_cols=["customer_id"],
            rename_cols={}
        )

    except FileNotFoundError:
        # Le comportement attendu est respecté
        pass

    else:
        # Le test échoue si aucune erreur n'est déclenchée
        assert False, "Une FileNotFoundError était attendue"
 