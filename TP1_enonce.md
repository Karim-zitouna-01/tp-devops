
MODULE DEVOPS & MLOPS — CYCLE INGÉNIEUR
TP guidés DevOps
Pipeline CI/CD avec GitHub Actions · Conteneurisation avec Docker · Déploiement sur Kubernetes

Partie 1 du module — TP 1, TP 2 et TP 3 (3 × 1 h 30)
Fil rouge : une API REST Python (FastAPI) testée, conteneurisée puis orchestrée
Enseignant : Mohamed Sahbi Bahroun
Année universitaire 2026–2027

# Table des matières
Table des matières	2
1. Présentation des TP	4
1.1 Les TP du cours en un coup d'œil	4
1.2 Organisation et évaluation	5
2. L'application fil rouge : API Catalogue	6
2.1 Arborescence du dépôt	6
2.2 Les dépendances	6
2.3 La logique métier	6
2.4 La base de données	7
2.5 Les routes de l'API	7
2.6 Les tests	8
3. Installation des outils	10
3.1 Git	10
3.2 Compte GitHub et jeton d'accès	11
3.3 Python et Visual Studio Code	11
3.4 WSL 2 et Docker Desktop	11
3.5 Minikube et kubectl	13
3.6 Récupérer le projet et lancer les tests en local	14
4. TP 1 — Pipeline CI/CD avec GitHub Actions (1 h 30)	16
4.1 Étape 1 — Préparer le dépôt (15 min)	16
4.2 Étape 2 — Créer le workflow CI (30 min)	18
4.3 Étape 3 — Introduire volontairement un test cassé (15 min)	20
4.4 Étape 4 — Ajouter un déploiement conditionnel (30 min)	22
4.5 Bonus	24
4.6 Questions de compréhension	24
5. TP 2 — Conteneurisation avec Docker (1 h 30)	26
5.1 Étape 1 — Écrire le Dockerfile de l'API (25 min)	26
5.2 Étape 2 — Orchestrer API + base de données avec Docker Compose (35 min)	28
5.3 Étape 3 — Vérification et débogage (30 min)	31
5.4 Questions de compréhension	32
6. TP 3 — Déploiement sur Kubernetes avec Minikube (1 h 30)	33
6.1 Étape 1 — Démarrer le cluster local (10 min)	33
6.2 Étape 2 — Écrire les manifests Kubernetes (35 min)	34
6.3 Étape 3 — Observer l'auto-réparation (25 min)	37
6.4 Étape 4 — Mettre à l'échelle manuellement (20 min)	37
6.5 Questions de compréhension	39
7. Fiches résumé des TP du cours	41
7.1 TP 4 — Tracking d'expériences avec MLflow (résumé)	41
7.2 TP 5 — Déploiement d'un modèle ML via API + Docker (résumé)	42
8. Annexes	44
8.1 Aide-mémoire des commandes	44
8.2 Tableau de dépannage	44
8.3 Conclusion	45

# 1. Présentation des TP
Ces travaux pratiques mettent en application immédiate les séances 3 à 8 du cours : gestion de version, intégration continue, déploiement continu, conteneurisation, orchestration. Les trois TP portent sur **la m****ême application** : on la teste automatiquement (TP 1), on l'emballe dans des conteneurs (TP 2), puis on la fait tourner sur un cluster Kubernetes (TP 3). À la fin, l'étudiant a parcouru toute la boucle DevOps : Code → Build → Test → Release → Deploy → Operate.
**Compétences visées**
• Automatiser la compilation et les tests à chaque git push (CI) et conditionner un déploiement à leur réussite (CD).
• Écrire un Dockerfile et un fichier docker-compose.yml pour une API et sa base de données.
• Déployer, réparer automatiquement et mettre à l'échelle une application sur Kubernetes.
• Diagnostiquer une erreur à partir des journaux (logs) d'un pipeline, d'un conteneur ou d'un pod.

Figure 1 — Progression des TP et étapes du pipeline CI/CD (schéma)
## 1.1 Les TP du cours en un coup d'œil
Le support de cours prévoit cinq TP de 1 h 30. Ce document détaille les trois TP de la partie DevOps ; les deux TP de la partie MLOps, qui réutilisent les mêmes outils, sont résumés ci-dessous et au chapitre 6.

## 1.2 Organisation et évaluation
•  Travail en binôme, un dépôt GitHub par binôme (public ou privé).
•  Chaque TP se termine par des **questions de compréhension** : leurs corrections sont données dans ce document, à consulter seulement après avoir cherché.
•  Les encadrés **bleus** donnent l'objectif, les **rouges** les pièges classiques, les **verts** les corrections, les **violets** le livrable à rendre.
•  Les captures d'écran de ce document sont des **reconstitutions** fidèles des interfaces ; les vôtres seront plus ou moins différentes selon les versions des outils.

# 2. L'application fil rouge : API Catalogue
Le cours prévoit « une application Python simple fournie par l'enseignant avec quelques tests unitaires pytest ». Voici cette application complète : une **API REST** de catalogue de produits écrite avec **FastAPI**. Elle est volontairement courte, mais réaliste : une logique métier pure (calcul de TVA), une base de données, des routes HTTP et deux niveaux de tests.
## 2.1 Arborescence du dépôt
Structure du projet
tp-devops/
├── .github/workflows/ci.yml   # pipeline CI/CD (TP 1)
├── app/
│   ├── __init__.py            # fichier vide : fait de app/ un paquet Python
│   ├── calculs.py             # règles métier (TVA, remises)
│   ├── database.py            # connexion SQLAlchemy + table produits
│   └── main.py                # routes de l'API FastAPI
├── k8s/deployment.yaml        # manifests Kubernetes (TP 3)
├── tests/
│   ├── test_calculs.py        # tests unitaires
│   └── test_api.py            # tests d'intégration
├── .dockerignore              # fichiers exclus de l'image (TP 2)
├── docker-compose.yml         # API + PostgreSQL (TP 2)
├── Dockerfile                 # recette de l'image (TP 2)
└── requirements.txt           # dépendances Python

## 2.2 Les dépendances
requirements.txt
# Dépendances de l'application (versions figées : même résultat sur tous les postes et dans la CI)
fastapi==0.115.6           # framework web de l'API REST
uvicorn[standard]==0.32.1  # serveur ASGI qui exécute l'API
sqlalchemy==2.0.36         # accès à la base (ORM)
psycopg2-binary==2.9.10    # pilote PostgreSQL (utilisé au TP2)
# Outils de qualité utilisés par la CI
httpx==0.28.1              # requis par le TestClient de FastAPI
pytest==8.3.4              # tests automatisés
pytest-cov==6.0.0          # mesure de couverture de code
flake8==7.1.1              # analyse statique (style, erreurs)

Figer les versions (==) est une pratique DevOps essentielle : sans cela, une nouvelle version d'une bibliothèque publiée la nuit peut casser le pipeline le lendemain matin alors que personne n'a modifié le code (« ça marchait hier »).
## 2.3 La logique métier
app/calculs.py
"""Règles métier pures (sans base ni réseau) : idéales pour des tests unitaires rapides."""

TAUX_TVA = 0.19  # taux de TVA normal appliqué dans le TP

def calculer_tva(montant_ht: float, taux: float = TAUX_TVA) -> float:
"""Renvoie le montant de TVA, arrondi au centime. Exemple : calculer_tva(100) -> 19.0"""
if montant_ht < 0:
raise ValueError("Le montant HT ne peut pas être négatif")
return round(montant_ht * taux, 2)

def prix_ttc(montant_ht: float, taux: float = TAUX_TVA) -> float:
"""Prix toutes taxes comprises = HT + TVA."""
return round(montant_ht + calculer_tva(montant_ht, taux), 2)

def appliquer_remise(prix: float, pourcentage: float) -> float:
"""Applique une remise comprise entre 0 et 100 %."""
if not 0 <= pourcentage <= 100:
raise ValueError("La remise doit être comprise entre 0 et 100 %")
return round(prix * (1 - pourcentage / 100), 2)

Ces fonctions ne dépendent ni d'une base ni du réseau : on peut les tester en quelques millisecondes. C'est la base de la pyramide des tests vue en séance 4.
## 2.4 La base de données
app/database.py
"""Connexion à la base de données.
PostgreSQL quand DATABASE_URL est fournie (TP2 docker-compose), SQLite sinon (poste local, CI, TP3)."""
import os

from sqlalchemy import Column, Float, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Principe « 12-factor app » : la configuration vient de l'environnement, jamais du code.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./local.db")

# check_same_thread n'existe que pour SQLite (FastAPI sert les requêtes sur plusieurs threads).
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
# pool_pre_ping : vérifie la connexion avant usage (utile si la base redémarre).
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()

class Produit(Base):
"""Table « produits » du catalogue."""
__tablename__ = "produits"
id = Column(Integer, primary_key=True)
nom = Column(String(100), nullable=False)
prix_ht = Column(Float, nullable=False)
stock = Column(Integer, default=0)

def get_session():
"""Fournit une session par requête HTTP et la ferme toujours à la fin (dépendance FastAPI)."""
session = SessionLocal()
try:
yield session
finally:
session.close()

## 2.5 Les routes de l'API
app/main.py
"""API REST du TP : catalogue de produits (FastAPI)."""
import os
import socket

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.calculs import prix_ttc
from app.database import Base, Produit, engine, get_session

VERSION = os.getenv("APP_VERSION", "1.0.0")      # fixée par le Dockerfile ou Kubernetes
Base.metadata.create_all(bind=engine)            # crée la table au démarrage (suffisant pour un TP)
app = FastAPI(title="TP DevOps — API Catalogue", version=VERSION)

class ProduitIn(BaseModel):
"""Données attendues pour créer un produit (validées automatiquement par FastAPI)."""
nom: str = Field(min_length=1, max_length=100)
prix_ht: float = Field(gt=0)
stock: int = Field(default=0, ge=0)

def en_dict(p: Produit) -> dict:
"""Convertit une ligne de la base en JSON, avec le prix TTC calculé."""
return {"id": p.id, "nom": p.nom, "prix_ht": p.prix_ht,
"prix_ttc": prix_ttc(p.prix_ht), "stock": p.stock}

@app.get("/")
def accueil():
# hote = nom du conteneur ou du pod : permet de voir la répartition de charge au TP3
return {"message": "API Catalogue opérationnelle", "version": VERSION,
"hote": socket.gethostname()}

@app.get("/health")
def health():
"""Sonde de santé : utilisée par Docker (HEALTHCHECK) et Kubernetes (probes)."""
return {"status": "ok"}

@app.get("/produits")
def lister(session: Session = Depends(get_session)):
return [en_dict(p) for p in session.query(Produit).order_by(Produit.id)]

@app.get("/produits/{produit_id}")
def lire(produit_id: int, session: Session = Depends(get_session)):
produit = session.get(Produit, produit_id)
if produit is None:
raise HTTPException(status_code=404, detail="Produit introuvable")
return en_dict(produit)

@app.post("/produits", status_code=201)
def creer(donnees: ProduitIn, session: Session = Depends(get_session)):
produit = Produit(**donnees.model_dump())
session.add(produit)
session.commit()          # écrit réellement en base
session.refresh(produit)  # récupère l'id généré
return en_dict(produit)

## 2.6 Les tests
tests/test_calculs.py
"""Tests UNITAIRES : une fonction isolée, exécution en millisecondes."""
import pytest

from app.calculs import appliquer_remise, calculer_tva, prix_ttc

def test_tva_sur_100_dinars():
assert calculer_tva(100) == 19.0          # l'exemple du cours

def test_prix_ttc():
assert prix_ttc(200) == 238.0

def test_remise_de_10_pourcent():
assert appliquer_remise(50, 10) == 45.0

def test_montant_negatif_refuse():
with pytest.raises(ValueError):           # le code doit lever une erreur
calculer_tva(-5)

tests/test_api.py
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

# 3. Installation des outils
Les captures correspondent à Windows 11, le cas le plus fréquent en salle de TP. Sous Linux ou macOS, les commandes équivalentes sont indiquées. Prévoir 30 à 45 minutes avant le TP 1 (idéalement à la maison) : le téléchargement de Docker Desktop et de l'image Minikube est long.

## 3.1 Git
Télécharger l'installateur sur **git-scm.com/download/win** puis garder les options par défaut, sauf le nom de la branche initiale : choisir **main**, comme sur GitHub.

Figure 2 — Installation de Git — imposer « main » comme branche initiale
Ouvrir ensuite un terminal (PowerShell, ou celui de VS Code) et déclarer son identité : chaque commit portera ce nom, ce qui permet de savoir qui a modifié quoi.
Terminal — configuration de Git
git --version                                       # vérifie l'installation
git config --global user.name  "Prénom Nom"         # auteur des commits
git config --global user.email "prenom.nom@etudiant.tn"
git config --global init.defaultBranch main         # si non choisi à l'installation
git config --list                                   # contrôle

## 3.2 Compte GitHub et jeton d'accès
Créer un compte sur **github.com** (adresse universitaire conseillée : le pack étudiant donne des minutes de GitHub Actions supplémentaires). Pour pousser depuis le terminal, GitHub n'accepte plus le mot de passe : au premier git push, Git Credential Manager ouvre le navigateur pour vous authentifier. Sinon, créer un jeton dans **Settings › Developer settings › Personal access tokens**.
## 3.3 Python et Visual Studio Code

Figure 3 — Installation de Python — case « Add python.exe to PATH » cochée
Installer **Visual Studio Code** (code.visualstudio.com) puis, dans l'onglet Extensions (Ctrl+Maj+X), ajouter : **Python** (Microsoft), **YAML** (Red Hat, vérifie l'indentation des workflows et manifests), **Docker** et **Kubernetes** (Microsoft).
## 3.4 WSL 2 et Docker Desktop
Sous Windows, Docker Desktop fait tourner ses conteneurs dans une petite machine Linux (WSL 2). Ouvrir PowerShell **en administrateur** :

Figure 4 — Activation de WSL 2 (redémarrage du PC nécessaire)
Télécharger ensuite **Docker Desktop** sur docker.com, garder l'option « Use WSL 2 instead of Hyper-V », redémarrer, puis accepter les conditions au premier lancement.

Figure 5 — Installation de Docker Desktop avec le moteur WSL 2
Terminal — vérifier Docker
docker version            # deux blocs « Client » et « Server » : le moteur tourne
docker run hello-world    # télécharge une image de test et lance un conteneur

Figure 6 — Premier conteneur : docker run hello-world
**Problèmes fréquents**
« error during connect … docker_engine: The system cannot find the file specified » : Docker Desktop n'est pas démarré. Lancez-le et attendez « Engine running » en bas à gauche.
Virtualisation désactivée : l'activer dans le BIOS (Intel VT-x / AMD-V).
## 3.5 Minikube et kubectl
**kubectl** est le client en ligne de commande de Kubernetes ; **Minikube** crée un cluster Kubernetes d'un seul nœud sur le poste, ici à l'intérieur de Docker.
Installation de Minikube et kubectl
# Windows (PowerShell) — winget est fourni avec Windows 10/11
winget install Kubernetes.minikube
winget install Kubernetes.kubectl

# Linux (x86-64)
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube
curl -LO "https://dl.k8s.io/release/$(curl -Ls https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install kubectl /usr/local/bin/kubectl

# macOS
brew install minikube kubectl

Figure 7 — Contrôle final : tous les outils répondent
**À préparer avant la première séance**
Avant le TP 1 : la capture ci-dessus (toutes les versions s'affichent) et l'adresse de votre compte GitHub.
## 3.6 Récupérer le projet et lancer les tests en local
Créer le dossier tp-devops avec les fichiers du chapitre 2 (ou décompresser l'archive fournie), l'ouvrir dans VS Code (Fichier › Ouvrir le dossier), puis dans le terminal intégré :
Terminal VS Code
python -m venv .venv                 # environnement virtuel propre au projet
.venv\Scripts\activate               # Windows   (Linux/macOS : source .venv/bin/activate)
pip install -r requirements.txt      # installe les dépendances figées
pytest tests/ -v                     # lance les 8 tests
uvicorn app.main:app --reload        # démarre l'API sur http://127.0.0.1:8000

Figure 8 — Les 8 tests passent en local dans VS Code
Un .gitignore évite de pousser des fichiers inutiles : y mettre .venv/, __pycache__/, *.db et .pytest_cache/.

# 4. TP 1 — Pipeline CI/CD avec GitHub Actions (1 h 30)
**Objectif du TP (cours, p. 24)**
Mettre en place, de bout en bout, un pipeline d'intégration continue qui exécute automatiquement les tests de l'application à chaque push, puis un pipeline de déploiement continu simple, déclenché seulement si les tests réussissent.

**Rappel de cours.** L'intégration continue répond à la question « mon code fonctionne-t-il toujours une fois intégré à celui des autres ? ». Le pipeline est décrit dans un fichier YAML versionné avec le code (*pipeline as code*) : il est relu, commenté et historisé comme le reste.

## 4.1 Étape 1 — Préparer le dépôt (15 min)
Sur github.com, cliquer sur **New repository**, nommer le dépôt tp-devops, **ne pas** cocher « Add a README » (le dépôt doit être vide pour recevoir le premier push), puis **Create repository**.

Figure 9 — Création du dépôt vide tp-devops sur GitHub
Terminal — commandes du cours, commentées
git init                                     # crée le dépôt local (.git/)
git add .                                    # prépare TOUS les fichiers (index)
git commit -m "Initial commit"               # enregistre un instantané
git branch -M main                           # s'assure que la branche s'appelle main
git remote add origin https://github.com/<votre-compte>/tp-devops.git
git push -u origin main                      # envoie sur GitHub ; -u mémorise la cible

Figure 10 — Premier push : la branche main existe maintenant sur GitHub
**Erreurs fréquent****es**
« remote: Permission denied » : mauvais compte mémorisé. Ouvrir « Gestionnaire d'identification Windows », supprimer l'entrée git:https://github.com et repousser.
« rejected … fetch first » : le dépôt GitHub n'était pas vide (README coché). Faire git pull origin main --allow-unrelated-histories puis repousser.
## 4.2 Étape 2 — Créer le workflow CI (30 min)
Créer le dossier .github/workflows/ (le point au début est obligatoire) puis le fichier ci.yml. Version minimale donnée par le cours :
.github/workflows/ci.yml — version du cours
name: CI
on: [push, pull_request]
jobs:
test:
runs-on: ubuntu-latest
steps:
- uses: actions/checkout@v4
- uses: actions/setup-python@v5
with:
python-version: '3.11'
- run: pip install -r requirements.txt
- run: pytest tests/ -v

Lecture ligne par ligne :

Figure 11 — Le fichier ci.yml dans VS Code, puis commit et push
Ouvrir l'onglet **Actions** du dépôt : le workflow démarre tout seul quelques secondes après le push (pastille jaune = en cours), puis passe au vert.

Figure 12 — Onglet Actions : première exécution en cours (pastille jaune)

Figure 13 — Détail de l'exécution : chaque étape est verte, les 8 tests passent
**Ce qu'il faut observer**
Le pipeline est vert si toutes les étapes ont renvoyé le code 0.
Durée typique : 30 à 45 s, dont la moitié pour pip install. L'option cache: pip de setup-python (version finale, § 4.4) fait gagner 10 à 15 s dès la 2e exécution.
## 4.3 Étape 3 — Introduire volontairement un test cassé (15 min)
On simule une régression : un développeur modifie le taux de TVA par erreur dans app/calculs.py.
app/calculs.py — modification
TAUX_TVA = 0.18  # ERREUR VOLONTAIRE : le bon taux est 0.19

Terminal
git commit -am "Mise à jour du taux de TVA"     # -a : ajoute les fichiers déjà suivis
git push

Figure 14 — Pipeline en échec : le journal montre le test fautif et la valeur obtenue (18.0 au lieu de 19.0)
GitHub envoie aussi un courriel « Run failed » à l'auteur du commit : c'est le **fail fast** du cours, un retour en moins d'une minute au lieu d'un bug découvert en production.
**Question 1 —** Pourquoi 3 tests échouent-ils alors qu'une seule ligne a changé ?
**Question 2 —** Lire le journal : quelle ligne indique la cause exacte de l'échec ?
**Correction**
**Q1** — Trois tests dépendent du taux : test_tva_sur_100_dinars (19 attendu), test_prix_ttc (238 attendu) et test_creer_puis_lire_un_produit (prix TTC 59,5 attendu). Un test d'intégration détecte donc aussi une erreur de logique métier.
**Q2** — La ligne E   assert 18.0 == 19.0 : pytest affiche la valeur obtenue puis la valeur attendue. On remonte ensuite au fichier et à la fonction cités.
**Correction** — remettre TAUX_TVA = 0.19, puis git commit -am "Correction du taux de TVA" et git push : l'exécution CI #3 repasse au vert.

Figure 15 — Historique : vert, rouge, puis retour au vert après correction
## 4.4 Étape 4 — Ajouter un déploiement conditionnel (30 min)
On ajoute un second job deploy qui ne s'exécute que si les tests réussissent (needs) et seulement sur la branche main (if). Le déploiement est simulé par un echo ; au TP 3 il sera remplacé par un vrai déploiement. Voici le fichier final, enrichi et commenté :
.github/workflows/ci.yml — version finale commentée (livrable)
# Pipeline CI/CD du TP 1 — fichier .github/workflows/ci.yml
name: CI                                  # nom affiché dans l'onglet « Actions »

on:                                       # QUAND le pipeline se déclenche
push:
branches: [main]                      # à chaque push sur main
pull_request:
branches: [main]                      # à chaque Pull Request visant main
workflow_dispatch:                      # + bouton « Run workflow » (lancement manuel)

jobs:
# ---------------------------------------------------------------- job 1 : intégration continue
test:
name: Lint et tests
runs-on: ubuntu-latest                # machine virtuelle neuve fournie par GitHub
steps:
- name: Récupérer le code
uses: actions/checkout@v4         # clone le dépôt dans la machine virtuelle

- name: Installer Python 3.11
uses: actions/setup-python@v5
with:
python-version: '3.11'          # entre guillemets ! (sinon 3.10 serait lu 3.1)
cache: pip                      # réutilise les paquets d'une exécution à l'autre

- name: Installer les dépendances
run: pip install -r requirements.txt

- name: Analyse statique (flake8)
run: flake8 app/ tests/ --max-line-length=120

- name: Tests unitaires et d'intégration
run: pytest tests/ -v --cov=app --cov-report=term-missing

# ---------------------------------------------------------------- job 2 : déploiement continu
deploy:
name: Déploiement staging
needs: test                           # ne démarre QUE si le job « test » a réussi
if: github.ref == 'refs/heads/main'   # seulement sur main (jamais pour une Pull Request)
runs-on: ubuntu-latest
environment: staging                  # environnement visible dans GitHub (historique)
steps:
- uses: actions/checkout@v4
- name: Simuler un déploiement
run: |
echo "Déploiement de la version ${{ github.sha }} vers l'environnement de staging..."
echo "Auteur du commit : ${{ github.actor }}"
echo "Déploiement terminé."

Figure 16 — Les deux jobs en succès : « Déploiement staging » a démarré après « Lint et tests »
Ouvrir ensuite une Pull Request depuis une branche feature/remise : le job de tests s'exécute, mais deploy apparaît **grisé (skipped)** car la condition if est fausse.
### Pour aller plus loin : protéger la branche main
Dans **Settings › Branches › Add branch ruleset**, cibler main, cocher « Require a pull request before merging » et « Require status checks to pass », puis choisir le contrôle « Lint et tests ». Le bouton **Mer****ge** d'une Pull Request reste alors bloqué tant que le pipeline est rouge : c'est le « garde-fou imposé par l'outil » de l'exemple Google du cours (séance 4).

Figure 17 — Pull Request bloquée : le merge est impossible tant que les tests échouent ; deploy est ignoré
## 4.5 Bonus
•  **Badge** : ajouter dans README.md la ligne ![CI](https://github.com/<compte>/tp-devops/actions/workflows/ci.yml/badge.svg) ; le badge vert/rouge s'affiche sur la page d'accueil du dépôt.
•  **Matrice** : tester sur plusieurs versions de Python en parallèle avec strategy: matrix: python-version: ['3.11', '3.12'] et python-version: ${{ matrix.python-version }}.
•  **Couverture minimale** : pytest --cov=app --cov-fail-under=80 fait échouer le pipeline si moins de 80 % du code est couvert par les tests.
## 4.6 Questions de compréhension
**Question 1 —** Quelle est la différence entre un **job** et un **step** ? Que se passe-t-il si on retire needs: test ?
**Question 2 —** Le pipeline final fait-il du **Continuous Delivery** ou du **Continuous Deployment** ? Que faudrait-il changer pour passer de l'un à l'autre ?
**Question 3 —** Pourquoi écrire python-version: '3.11' entre guillemets ?
**Question 4 —** Quelle métrique DORA l'étape 3 améliore-t-elle directement ? Justifier.
**Question 5 —** Un étudiant écrit le mot de passe de son serveur directement dans ci.yml. Quel est le risque et quelle est la bonne pratique ?
**Correction des questions**
**1.** Un job est un ensemble de steps exécutés sur une même machine ; les steps d'un job partagent les fichiers, alors que deux jobs tournent sur deux machines distinctes. Sans needs, test et deploy démarrent **en parallèle** : on pourrait déployer du code dont les tests échouent.
**2.** Le déploiement vers staging est automatique, mais la mise en production n'existe pas encore. Avec un job production protégé par un environment à approbation manuelle, on obtient du **Continuous Delivery** (un humain déclenche la production). Sans approbation, chaque commit vert sur main irait en production : **Continuous Deployment**.
**3.** En YAML, 3.10 sans guillemets est un nombre décimal lu 3.1 ; les guillemets en font une chaîne. Même piège pour 3.20.
**4.** Le **Change Failure Rate** (moins de déploiements défectueux, car la régression est bloquée avant) et le **Lead Time for Changes** (retour en moins d'une minute au lieu d'un test manuel).
**5.** Le dépôt (et son historique) est lisible par d'autres : le secret est compromis même s'il est supprimé ensuite. Il faut le déclarer dans **Settings › Secrets and variables › Actions** et l'utiliser avec ${{ secrets.NOM_DU_SECRET }} ; GitHub le masque (***) dans les journaux.
**Livrable du TP 1 (cours, p. 25)**
1. Une capture du pipeline en succès (les deux jobs verts).
2. Une capture d'un pipeline en échec avec le message d'erreur lisible.
3. Le fichier ci.yml final commenté.
4. Les réponses aux questions 1 à 5.

# 5. TP 2 — Conteneurisation avec Docker (1 h 30)
**Objectif du TP (cours, p. 26)**
Conteneuriser l'application web (API + base de données) et la faire fonctionner via Docker Compose.

**Rappel de cours.** Une **image** est un modèle en lecture seule (le code + ses dépendances) ; un **conteneur** est une instance en cours d'exécution de cette image ; le **Dockerfile** est la recette qui construit l'image, couche par couche. Le conteneur partage le noyau de l'hôte : il démarre en une seconde, là où une machine virtuelle met une minute.
## 5.1 Étape 1 — Écrire le Dockerfile de l'API (25 min)
Le cours donne la recette de base ; elle est reprise ici avec trois ajouts commentés : variables d'environnement Python, utilisateur non root, chemin app.main:app adapté à notre arborescence.
Dockerfile (racine du projet)
# ---- Image de base : Python officiel, variante « slim » (≈ 50 Mo au lieu de ≈ 1 Go)
FROM python:3.11-slim

# ---- Réglages Python adaptés aux conteneurs
ENV PYTHONDONTWRITEBYTECODE=1 \
PYTHONUNBUFFERED=1 \
APP_VERSION=1.0.0
# PYTHONDONTWRITEBYTECODE : pas de fichiers .pyc inutiles dans l'image
# PYTHONUNBUFFERED       : les print/logs sortent immédiatement (visibles avec docker logs)

# ---- Répertoire de travail dans le conteneur (créé s'il n'existe pas)
WORKDIR /app

# ---- 1) Dépendances d'abord : cette couche reste en CACHE tant que requirements.txt ne change pas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ---- 2) Code ensuite : modifier main.py ne relance PAS le long pip install
COPY . .

# ---- Sécurité : utilisateur sans privilèges, propriétaire de /app (SQLite y écrit local.db)
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

# ---- Documentation du port écouté (n'ouvre rien à lui seul : c'est -p qui publie le port)
EXPOSE 8000

# ---- Commande lancée au démarrage du conteneur (forme JSON = pas de shell intermédiaire)
# 0.0.0.0 : écouter sur toutes les interfaces, sinon l'API serait injoignable depuis l'hôte
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

.dockerignore
# Fichiers à NE PAS envoyer au moteur Docker (image plus petite, build plus rapide, pas de secrets)
.git
.github
.venv
__pycache__/
*.pyc
.pytest_cache/
*.db
k8s/
.env

Terminal — commandes du cours
docker build -t tp-api:1.0 .        # -t nom:version ; « . » = contexte (dossier courant)
docker images                        # liste les images locales
docker run -p 8000:8000 tp-api:1.0   # -p hôte:conteneur ; Ctrl+C pour arrêter

Figure 18 — Construction de l'image tp-api:1.0 : six étapes, chacune produit une couche
Modifier une ligne de app/main.py puis relancer docker build : les étapes 1 à 4 affichent **CACHED** et la construction prend quelques secondes au lieu de 40 s. C'est l'intérêt de copier requirements.txt avant le reste du code.
Lancer le conteneur puis ouvrir **http://localhost:8000/docs** : FastAPI génère automatiquement une documentation interactive (Swagger UI) qui permet de tester chaque route.

Figure 19 — L'API conteneurisée répond : documentation Swagger générée par FastAPI sur /docs
« hote » vaut l'identifiant court du conteneur : la réponse vient bien de l'intérieur du conteneur, et non d'un serveur lancé sur le poste.
**Erreurs fréquentes**
« Bind for 0.0.0.0:8000 failed: port is already allocated » : un autre programme (souvent le uvicorn lancé au chapitre 3) occupe le port 8000. L'arrêter, ou publier un autre port de l'hôte : docker run -p 8080:8000 tp-api:1.0 puis http://localhost:8080.
L'API ne répond pas alors que le conteneur tourne : vérifier --host 0.0.0.0 dans CMD. Avec 127.0.0.1, l'API n'écoute qu'à l'intérieur du conteneur.
« sqlite3.OperationalError: unable to open database file » : l'utilisateur non root n'a pas le droit d'écrire dans /app. D'où le chown -R appuser /app du Dockerfile.
## 5.2 Étape 2 — Orchestrer API + base de données avec Docker Compose (35 min)
Jusqu'ici, l'API utilise SQLite, un simple fichier à l'intérieur du conteneur. On ajoute une vraie base **PostgreSQL** dans un second conteneur. Docker Compose décrit les deux services dans un seul fichier et les démarre ensemble, sur un réseau privé où chaque service est joignable par son nom.
docker-compose.yml
# docker-compose.yml — l'API et sa base PostgreSQL démarrent ensemble
# (la ligne « version: "3.9" » du cours est désormais facultative : Compose v2 l'ignore)
services:

api:                                  # service 1 : notre API
build: .                            # construit l'image à partir du Dockerfile du dossier courant
image: tp-api:1.0                   # nom donné à l'image construite (réutilisé au TP 3)
ports:
- "8000:8000"                     # port de l'HÔTE : port du CONTENEUR
environment:
# « db » = nom du service ci-dessous : Compose fournit un DNS interne entre conteneurs
- DATABASE_URL=postgresql://user:pass@db:5432/appdb
depends_on:
db:
condition: service_healthy      # attend que PostgreSQL soit PRÊT, pas seulement démarré
restart: unless-stopped             # redémarre l'API si elle plante

db:                                   # service 2 : la base de données
image: postgres:15                  # image officielle, téléchargée depuis Docker Hub
environment:
- POSTGRES_USER=user
- POSTGRES_PASSWORD=pass          # TP uniquement : en vrai, utiliser un fichier .env non versionné
- POSTGRES_DB=appdb
volumes:
- db_data:/var/lib/postgresql/data   # les données survivent à la suppression du conteneur
healthcheck:                        # Compose teste la base toutes les 5 s
test: ["CMD-SHELL", "pg_isready -U user -d appdb"]
interval: 5s
timeout: 3s
retries: 10

volumes:
db_data:                              # volume nommé, géré par Docker

Terminal (la commande du cours « docker-compose » avec tiret est l'ancienne syntaxe, encore acceptée)
docker compose up --build          # construit puis lance les deux services (Ctrl+C pour arrêter)
docker compose up --build -d       # idem en arrière-plan (detached)
docker compose ps                  # état des services

Figure 20 — docker compose up : réseau, volume et deux conteneurs ; l'API attend que la base soit « Healthy »

Figure 21 — Docker Desktop : la pile tp-devops et ses deux conteneurs en cours d'exécution
Créer un produit, puis le relire. Sous Windows, utiliser curl.exe (le curl de PowerShell est un alias d'une autre commande) ou simplement la page /docs, bouton **Try it out**.
Terminal Windows (sous Linux/macOS : apostrophes autour du JSON et « \ » au lieu de « ^ »)
curl.exe -X POST http://localhost:8000/produits -H "Content-Type: application/json" ^
-d "{\"nom\": \"Clavier\", \"prix_ht\": 50, \"stock\": 3}"
curl.exe http://localhost:8000/produits
# Réponse : [{"id":1,"nom":"Clavier","prix_ht":50.0,"prix_ttc":59.5,"stock":3}]

## 5.3 Étape 3 — Vérification et débogage (30 min)
Terminal — commandes de diagnostic
docker compose logs -f api                 # suit les journaux de l'API (Ctrl+C pour quitter)
docker exec -it tp-devops-api-1 bash       # ouvre un shell DANS le conteneur de l'API
whoami ; pwd ; ls                      #   -> appuser, /app, fichiers copiés par COPY
env | grep DATABASE                    #   -> l'URL injectée par Compose
exit
docker exec -it tp-devops-db-1 psql -U user -d appdb -c "SELECT * FROM produits;"

Figure 22 — Journaux de l'API et contrôle direct dans PostgreSQL : le produit est bien en base
### Expérience : la persistance des données
Terminal
docker compose down        # supprime les conteneurs et le réseau... mais PAS le volume
docker compose up -d       # recrée tout
curl.exe http://localhost:8000/produits    # -> le Clavier est toujours là
docker compose down -v     # -v supprime AUSSI les volumes : les données sont perdues

**Erreurs fréquentes**
« connection refused » ou « could not translate host name "db" » dans les logs de l'API : l'URL contient localhost au lieu de db. Dans un conteneur, localhost désigne le conteneur lui-même, pas la base.
L'API redémarre en boucle au premier lancement : sans condition: service_healthy, elle démarre avant que PostgreSQL accepte les connexions (le depends_on simple du cours n'attend que le démarrage du conteneur).
Modification du code sans effet : relancer avec --build, sinon Compose réutilise l'ancienne image.
## 5.4 Questions de compréhension
**Question 1 —** Quelle différence entre docker stop, docker rm et docker rmi ?
**Question 2 —** Pourquoi COPY requirements.txt . est-il placé avant COPY . . ?
**Question 3 —** Le conteneur de l'API et celui de la base sont-ils dans la même « machine » ? Comment l'API trouve-t-elle l'adresse de la base ?
**Quest****ion 4 —** Que deviennent les données après docker compose down ? Et après docker compose down -v ?
**Question 5 —** Citer deux différences entre ce conteneur et une machine virtuelle (séance 6).
**Correction des questions**
**1.** stop arrête le conteneur (il existe toujours, docker ps -a le montre) ; rm supprime le conteneur arrêté ; rmi supprime l'image (impossible tant qu'un conteneur l'utilise).
**2.** Chaque instruction crée une couche mise en cache. Tant que requirements.txt ne change pas, la couche du pip install est réutilisée : seul le code est recopié. Dans l'ordre inverse, la moindre modification du code relance l'installation complète des dépendances.
**3.** Deux conteneurs isolés sur le même hôte, reliés par le réseau tp-devops_default créé par Compose. Le DNS interne de Docker résout le nom de service db en adresse IP du conteneur de la base.
**4.** down supprime conteneurs et réseau mais conserve le volume nommé db_data : les données sont retrouvées au prochain up. down -v supprime aussi le volume : les données sont perdues.
**5.** Le conteneur partage le noyau Linux de l'hôte, une VM embarque un système complet. Le conteneur pèse quelques centaines de Mo (219 Mo ici) et démarre en une seconde, contre plusieurs Go et une minute pour une VM.
**Livrable du TP 2 (cours, p. 2****7)**
1. Le Dockerfile et le .dockerignore commentés.
2. Le fichier docker-compose.yml.
3. Une capture montrant l'API et la base fonctionnant ensemble (docker compose ps ou Docker Desktop) et une réponse de GET /produits contenant un produit.
4. Les réponses aux questions 1 à 5.

# 6. TP 3 — Déploiement sur Kubernetes avec Minikube (1 h 30)
**Objectif du TP (cours, p. 28)**
Déployer l'application conteneurisée du TP 2 sur un cluster Kubernetes local (Minikube), et observer l'auto-réparation et la mise à l'échelle.

**Rappel de cours.** Kubernetes compare en permanence l'**état réel** du cluster à l'**état désiré** déclaré dans des fichiers YAML, et corrige les écarts. On ne lui dit pas « lance un conteneur » (impératif) mais « il doit toujours y avoir 3 pods de cette image » (déclaratif).

## 6.1 Étape 1 — Démarrer le cluster local (10 min)
Terminal — commandes du cours
minikube start --driver=docker      # crée un cluster d'un nœud dans un conteneur Docker
kubectl get nodes                   # le nœud doit être « Ready »

Figure 23 — Démarrage de Minikube : le cluster d'un nœud est prêt
Le cluster Minikube a **son propre** moteur de conteneurs : il ne voit pas les images construites sur le poste au TP 2. Il faut donc y charger l'image (étape absente du cours, source de l'erreur la plus fréquente de ce TP) :
Terminal — rendre l'image visible par le cluster
docker build -t tp-api:1.0 .            # si l'image du TP 2 n'existe plus
minikube image load tp-api:1.0          # copie l'image du poste vers le cluster
minikube image ls | findstr tp-api      # vérification (Linux/macOS : grep au lieu de findstr)

## 6.2 Étape 2 — Écrire les manifests Kubernetes (35 min)
Le manifeste du cours est repris et complété : imagePullPolicy, sondes de santé (/health), ressources et version. Les deux objets sont dans le même fichier, séparés par ---.
k8s/deployment.yaml
# =====================================================================
# k8s/deployment.yaml — TP 3 : l'API Catalogue sur Kubernetes
# =====================================================================
# 1) Deployment : l'ÉTAT DÉSIRÉ — « je veux toujours 3 pods de l'image tp-api:1.0 »
apiVersion: apps/v1
kind: Deployment
metadata:
name: tp-api
labels:
app: tp-api
spec:
replicas: 3                         # nombre de pods maintenus en permanence
selector:
matchLabels:
app: tp-api                     # le Deployment gère les pods qui portent ce label...
template:                           # ...et voici le MODÈLE de ces pods
metadata:
labels:
app: tp-api                   # ...donc ce label doit être IDENTIQUE au selector
spec:
containers:
- name: tp-api
image: tp-api:1.0           # l'image construite au TP 2
imagePullPolicy: IfNotPresent   # image chargée dans Minikube : ne pas la chercher sur Docker Hub
ports:
- containerPort: 8000     # port écouté par uvicorn
env:
- name: APP_VERSION       # affichée par GET / (utile pour suivre une mise à jour)
value: "1.0.0"
readinessProbe:             # le pod ne reçoit du trafic qu'une fois PRÊT
httpGet: { path: /health, port: 8000 }
initialDelaySeconds: 3
periodSeconds: 5
livenessProbe:              # Kubernetes redémarre le conteneur s'il ne répond plus
httpGet: { path: /health, port: 8000 }
initialDelaySeconds: 10
periodSeconds: 10
resources:                  # réservation et plafond (indispensables pour l'autoscaling)
requests: { cpu: 100m, memory: 128Mi }
limits:   { cpu: 500m, memory: 256Mi }
---
# 2) Service : adresse STABLE qui répartit le trafic entre les pods « app: tp-api »
apiVersion: v1
kind: Service
metadata:
name: tp-api-service
spec:
type: LoadBalancer                  # sur Minikube : exposé avec « minikube service » ou « minikube tunnel »
selector:
app: tp-api                       # cible : tous les pods portant ce label
ports:
- port: 80                        # port du Service
targetPort: 8000                # port du conteneur

Terminal
kubectl apply -f k8s/deployment.yaml   # crée (ou met à jour) les objets décrits
kubectl get pods                        # les 3 pods de l'API
kubectl get services                    # le Service et son port
minikube service tp-api-service --url   # ouvre un accès depuis le poste (garder ce terminal ouvert)

Figure 24 — kubectl apply : 3 pods « Running » et un Service LoadBalancer
Interroger le Service plusieurs fois : le champ hote change, car le Service répartit les requêtes entre les trois pods.

Figure 25 — Répartition de charge : chaque requête est servie par l'un des trois pods
**Erreurs fréquentes**
STATUS ErrImagePull ou ImagePullBackOff : Kubernetes cherche tp-api:1.0 sur Docker Hub. Faire minikube image load tp-api:1.0 et vérifier imagePullPolicy: IfNotPresent (kubectl describe pod <nom> affiche la cause exacte dans « Events »).
EXTERNAL-IP reste <pending> : normal sur Minikube, il n'y a pas de répartiteur de charge cloud. Utiliser minikube service … --url ou lancer minikube tunnel dans un terminal à part.
kubectl get endpoints tp-api-service vide : les labels du selector du Service ne correspondent à aucun pod (faute de frappe dans app: tp-api).
Sans DATABASE_URL, chaque pod utilise sa propre base SQLite : un produit créé via un pod n'est pas visible depuis les autres. C'est voulu ici pour rester simple, mais cela illustre une règle importante : les pods doivent être **sans état** (stateless). En production, la base est un service externe (base managée) ou un StatefulSet avec volume persistant.
## 6.3 Étape 3 — Observer l'auto-réparation (25 min)
Terminal
kubectl delete pod tp-api-7d9c6b8f5d-4kq2x   # on « tue » un pod à la main
kubectl get pods                                  # un nouveau pod a déjà été recréé
kubectl get pods -w                               # -w : suivre les changements en direct (Ctrl+C)
kubectl describe deployment tp-api                # section Events : historique des actions

Figure 26 — Auto-réparation : le pod supprimé est remplacé en quelques secondes, l'état désiré (3/3) est rétabli
Le pod …-r2v8n a 5 secondes : le contrôleur du Deployment (un **ReplicaSet**) a constaté 2 pods au lieu de 3 et en a créé un nouveau, sans intervention humaine. Le Service a automatiquement retiré l'ancien pod de sa liste et ajouté le nouveau dès que sa sonde readinessProbe a répondu.
## 6.4 Étape 4 — Mettre à l'échelle manuellement (20 min)
Terminal
kubectl scale deployment tp-api --replicas=5   # nouvel état désiré : 5 pods
kubectl get pods                               # 2 pods supplémentaires apparaissent
minikube dashboard                             # interface web du cluster (nouvel onglet du navigateur)

Figure 27 — Tableau de bord Kubernetes après « kubectl scale --replicas=5 » : 5 pods en cours d'exécution
### Bonus 1 — Mise à jour progressive (rolling update) et retour arrière
Changer la configuration du template provoque une mise à jour **progressive** : Kubernetes crée des pods en version 2 et supprime les anciens au fur et à mesure, sans interruption de service (stratégie Rolling de la séance 5).
Terminal
kubectl set env deployment/tp-api APP_VERSION=2.0.0   # modifie le template -> nouveaux pods
kubectl rollout status deployment/tp-api              # suit la mise à jour jusqu'à la fin
kubectl rollout history deployment/tp-api             # révisions 1 et 2
kubectl rollout undo deployment/tp-api                # retour arrière vers la révision 1

Figure 28 — Rolling update vers la version 2.0.0 puis retour arrière avec « rollout undo »
### Bonus 2 — Mise à l'échelle automatique (HPA)
Terminal
minikube addons enable metrics-server                                # mesure le CPU des pods
kubectl autoscale deployment tp-api --cpu-percent=70 --min=2 --max=10   # HPA du cours : seuil 70 % CPU
kubectl get hpa                                                     # TARGETS : utilisation actuelle / 70 %

Le Horizontal Pod Autoscaler ajoute des pods si le CPU moyen dépasse 70 % de la réservation (requests.cpu: 100m), puis les retire quand la charge baisse. Sans le bloc resources.requests du manifeste, la colonne TARGETS affiche <unknown> et rien ne se passe.
## 6.5 Questions de compréhension
**Question 1 —** Quel composant a recréé le pod supprimé ? Pourquoi dit-on que Kubernetes est « déclaratif » ?
**Question 2**** —** À quoi sert le selector du Deployment ? Que se passe-t-il s'il ne correspond pas aux labels du template ?
**Question 3 —** Pourquoi EXTERNAL-IP reste-t-elle <pending> sur Minikube, et pas sur un cluster cloud (GKE, EKS, AKS) ?
**Question 4 —** Quelle est la différence entre readinessProbe et livenessProbe ?
**Question 5 —** Quelle stratégie de déploiement de la séance 5 est utilisée par kubectl set env ? Quel est son principal inconvénient ?
**Question 6 —** Comment relier ce TP au job deploy du TP 1 pour obtenir un vrai pipeline CI/CD ?
**Correction des questions**
**1.** Le contrôleur du Deployment, via son ReplicaSet (Controller Manager du Control Plane) : il observe 2 pods au lieu des 3 déclarés et en crée un. On décrit le résultat voulu (3 pods), pas les actions : la boucle de réconciliation se charge de l'atteindre et de le maintenir.
**2.** Il indique quels pods appartiennent au Deployment. S'il ne correspond pas aux labels du template, kubectl apply est refusé (« selector does not match template labels ») ; un Service au selector erroné, lui, est accepté mais n'a aucun endpoint et ne répond pas.
**3.** Le type LoadBalancer demande au fournisseur cloud de créer un répartiteur de charge public. Minikube tourne sur le poste, sans fournisseur cloud : personne n'attribue d'IP. minikube tunnel simule ce rôle.
**4.** readiness : « le pod peut-il recevoir du trafic ? » (sinon il est retiré du Service, sans redémarrage). liveness : « le conteneur est-il encore vivant ? » (sinon Kubernetes le redémarre).
**5.** Le Rolling update : les pods sont remplacés progressivement. Inconvénient : pendant la mise à jour, les versions 1 et 2 cohabitent et le retour arrière n'est pas instantané (il refait un rolling).
**6.** Le job deploy construit l'image avec le SHA du commit, la pousse dans un registre (ghcr.io, Docker Hub), puis exécute kubectl set image deployment/tp-api tp-api=ghcr.io/<compte>/tp-api:<sha> avec un kubeconfig stocké dans les secrets GitHub (voir l'exercice 13 du recueil d'exercices).
**Livrable du TP 3 (cours, p. 29)**
1. Le fichier k8s/deployment.yaml commenté.
2. Une capture montrant qu'un pod supprimé manuellement est recréé automatiquement (preuve de l'auto-réparation).
3. Une capture de kubectl get pods après la mise à l'échelle à 5 réplicas.
4. Les réponses aux questions 1 à 6.
Fin de séance — libérer les ressources
minikube stop        # arrête le cluster (libère la mémoire) ; minikube start le relance
minikube delete      # supprime complètement le cluster

# 7. Fiches résumé des TP du cours
Ce chapitre résume les cinq TP prévus par le support de cours : les trois TP DevOps détaillés ci-dessus, puis les deux TP de la partie MLOps, qui réutilisent directement leurs acquis (un modèle de machine learning est traité comme une application : versionné, conteneurisé, exposé par une API, supervisé).

## 7.1 TP 4 — Tracking d'expériences avec MLflow (résumé)
**Objectif**
Entraîner plusieurs variantes d'un modèle de classification, suivre chaque expérience avec MLflow, et identifier la meilleure configuration via l'interface de comparaison.
•  **Installation (20 min)** : pip install mlflow scikit-learn pandas puis mlflow ui, interface sur http://localhost:5000.
•  **Instrumentation (40 min)** : une double boucle teste n_estimators ∈ {50, 100, 200} et max_depth ∈ {3, 6, 10} sur le jeu de données Wine, soit 9 runs.
•  **Comparaison (20 min)** : sélectionner les 9 runs, « Compare », trier par accuracy, observer le lien entre max_depth et accuracy.
•  **Registre (10 min)** : « Register Model » sur le meilleur run, statut Staging.
entrainement.py — script du cours, commenté (random_state ajouté pour la reproductibilité)
import mlflow
import mlflow.sklearn                                  # sous-module pour enregistrer un modèle scikit-learn
from sklearn.datasets import load_wine
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

X, y = load_wine(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)  # graine fixée

for n_estimators in [50, 100, 200]:
for max_depth in [3, 6, 10]:
with mlflow.start_run():                       # 1 combinaison = 1 run tracé
mlflow.log_param("n_estimators", n_estimators)   # hyperparamètres
mlflow.log_param("max_depth", max_depth)
modele = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth,
random_state=42)
modele.fit(X_train, y_train)
mlflow.log_metric("accuracy", modele.score(X_test, y_test))  # métrique comparée
mlflow.sklearn.log_model(modele, "modele")  # l'artefact : le modèle lui-même

**Livrable attendu**
Capture du tableau de comparaison des 9 runs, meilleure configuration identifiée et justifiée (accuracy la plus haute sans signe évident de sur-apprentissage).
## 7.2 TP 5 — Déploiement d'un modèle ML via API + Docker (résumé)
**Objectif**
Exposer le modèle entraîné au TP 4 via une API REST, la conteneuriser avec Docker, et tester des prédictions en conditions réelles.
•  **Export (10 min)** : joblib.dump(meilleur_modele, "modele_final.pkl").
•  **API (30 min)** : FastAPI avec POST /predict (prédiction + confiance) et GET /health.
•  **Conteneur (30 min)** : même Dockerfile qu'au TP 2, en copiant aussi modele_final.pkl.
•  **Supervision (20 min)** : un script interroge /health toutes les 10 s et alerte si le code HTTP n'est pas 200.
main.py — API du TP 5 (code du cours, commenté)
from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import numpy as np

app = FastAPI(title="API de classification - TP MLOps")
modele = joblib.load("modele_final.pkl")          # chargé UNE fois au démarrage, pas à chaque requête

class Entree(BaseModel):
features: list[float]                         # 13 mesures chimiques d'un vin (jeu Wine)

@app.post("/predict")
def predict(entree: Entree):
donnees = np.array(entree.features).reshape(1, -1)   # 1 ligne, 13 colonnes
prediction = modele.predict(donnees)
probabilites = modele.predict_proba(donnees)
return {"prediction": int(prediction[0]),             # classe prédite (0, 1 ou 2)
"confiance": float(max(probabilites[0]))}     # probabilité de cette classe

@app.get("/health")
def health():
return {"status": "ok"}

supervision.py — corrigé de l'étape 4 du TP 5
import time
import requests                                    # pip install requests

URL = "http://localhost:8000/health"
while True:
try:
code = requests.get(URL, timeout=3).status_code
except requests.RequestException:
code = None                                # API injoignable
if code != 200:
print(time.strftime("%H:%M:%S"), "ALERTE : /health a répondu", code)
else:
print(time.strftime("%H:%M:%S"), "OK")
time.sleep(10)                                 # toutes les 10 secondes

**Livrable attendu**
Code de l'API, Dockerfile, capture d'une prédiction réussie via curl ou Swagger (/docs).

# 8. Annexes
## 8.1 Aide-mémoire des commandes

## 8.2 Tableau de dépannage

## 8.3 Conclusion
En trois séances, l'application a parcouru toute la boucle DevOps : le code est **intégré et testé** à chaque push (TP 1), **empaqueté** dans une image identique sur tous les postes (TP 2), puis **exploité** par un orchestrateur qui le répare et le met à l'échelle seul (TP 3). Chaque étape réduit le temps entre une idée et sa mise en production fiable, ce qui améliore les quatre métriques DORA : fréquence de déploiement, délai de mise en production, taux d'échec des changements et temps de restauration du service.
Pour s'entraîner, le recueil « Exercices corrigés — DevOps » propose des exercices sur chaque séance et un problème de synthèse : générer le pipeline CI/CD complet d'un projet donné.