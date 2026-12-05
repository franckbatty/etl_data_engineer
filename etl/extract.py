
# Importation de Pandas pour la manipulation des données
import pandas as pd


# Fonction d'extraction des données depuis un fichier CSV
def extract_data(filepath: str, select_cols: list, rename_cols: dict) -> pd.DataFrame:
    """
    Extrait les données d'un fichier CSV, sélectionne les colonnes
    demandées et les renomme.

    Args:
        filepath (str): Chemin du fichier CSV.
        select_cols (list): Liste des colonnes à sélectionner.
        rename_cols (dict): Dictionnaire de renommage des colonnes.

    Returns:
        pd.DataFrame: DataFrame contenant les données extraites.

    Raises:
        FileNotFoundError: Si le fichier CSV est introuvable.
        ValueError: Si une colonne demandée est absente.
    """

    # Lecture du fichier CSV
    df = pd.read_csv(filepath) 

    # Vérification de la présence des colonnes demandées
    missing_cols = [col for col in select_cols if col not in df.columns]

    if missing_cols:
        raise ValueError(
            f"Colonnes introuvables dans le fichier CSV : {missing_cols}"
        )

    # Sélection des colonnes demandées
    df = df[select_cols]

    # Renommage des colonnes
    df = df.rename(columns=rename_cols)

    # Retour du DataFrame extrait et préparé
    return df
