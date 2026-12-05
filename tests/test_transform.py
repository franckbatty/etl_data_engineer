
import pandas as pd

from etl.transform import transform_customers, transform_orders


# ============================================================
# TEST 1 : TRANSFORMATION DES DONNÉES CLIENTS
# ============================================================

def test_transform_customers():

    # Création d'un DataFrame de test contenant des données
    # volontairement mal formatées et un client en double.
    customers_df = pd.DataFrame({
        "id_client": [1, 2, 2],
        "email": ["  TEST@GMAIL.COM ", "USER@GMAIL.COM", "USER@GMAIL.COM"],
        "ville": [" brazzaville ", " POINTE-NOIRE ", " POINTE-NOIRE "],
        "date_inscription": ["2025-01-10", "2025-02-15", "2025-02-15"]
    })

    # Exécution de la transformation.
    result = transform_customers(customers_df)

    # Vérification du résultat.
    assert len(result) == 2
    assert result["email"].iloc[0] == "test@gmail.com"
    assert result["ville"].iloc[0] == "Brazzaville"
    assert pd.api.types.is_datetime64_any_dtype(result["date_inscription"])


# ============================================================
# TEST 2 : TRANSFORMATION DES COMMANDES
# ============================================================

def test_transform_orders():

    # Création d'un DataFrame de test contenant des données
    # mal formatées et une commande en double.
    orders_df = pd.DataFrame({
        "id_commande": [101, 102, 102],
        "produit": [" ordinateur ", " TELEPHONE ", " TELEPHONE "],
        "statut": [" COMPLETED ", " PENDING ", " PENDING "],
        "date_commande": ["2025-03-01", "2025-03-02", "2025-03-02"],
        "quantite": ["2", "3", "3"],
        "prix_unitaire": ["150000", "50000", "50000"]
    })

    # Exécution de la transformation.
    result = transform_orders(orders_df)
 
    # Vérification du résultat.
    assert len(result) == 2
    assert result["produit"].iloc[0] == "Ordinateur"
    assert result["statut"].iloc[0] == "completed"
    assert result["total_amount"].iloc[0] == 300000
    assert pd.api.types.is_datetime64_any_dtype(result["date_commande"])
