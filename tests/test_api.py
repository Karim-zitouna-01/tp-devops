"""Tests d'INTÉGRATION : l'API + la base (SQLite de test) fonctionnent ensemble."""
import os

os.environ["DATABASE_URL"] = "sqlite:///./test.db"   # base jetable, AVANT d'importer l'application

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)    # simule un client HTTP sans lancer de serveur


def test_health():
    reponse = client.get("/health")
    assert reponse.status_code == 200
    assert reponse.json() == {"status": "ok"}


def test_creer_puis_lire_un_produit():
    cree = client.post("/produits", json={"nom": "Clavier", "prix_ht": 50, "stock": 3})
    assert cree.status_code == 201
    produit = cree.json()
    assert produit["prix_ttc"] == 59.5
    assert client.get(f"/produits/{produit['id']}").json()["nom"] == "Clavier"


def test_produit_inexistant():
    assert client.get("/produits/999999").status_code == 404


def test_prix_negatif_refuse():
    assert client.post("/produits", json={"nom": "X", "prix_ht": -1}).status_code == 422


def test_accueil_indique_version_et_hote():
    corps = client.get("/").json()
    assert corps["message"] == "API Catalogue opérationnelle"
    assert {"version", "hote"} <= corps.keys()


def test_liste_contient_le_produit_cree():
    cree = client.post("/produits", json={"nom": "Souris", "prix_ht": 20, "stock": 5}).json()
    noms = [p["nom"] for p in client.get("/produits").json()]
    assert cree["nom"] in noms
