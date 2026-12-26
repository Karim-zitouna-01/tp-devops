# TP DevOps — API Catalogue

![CI](https://github.com/Karim-zitouna-01/tp-devops/actions/workflows/ci.yml/badge.svg)

API REST de catalogue de produits (FastAPI) utilisée comme fil rouge des trois TP DevOps :
elle est **testée automatiquement** (TP 1), **conteneurisée** (TP 2) puis **orchestrée** sur Kubernetes (TP 3).

## Arborescence

```
tp-devops/
├── .github/workflows/ci.yml   # pipeline CI/CD (TP 1)
├── app/
│   ├── calculs.py             # règles métier (TVA, remises)
│   ├── database.py            # connexion SQLAlchemy + table produits
│   └── main.py                # routes de l'API FastAPI
├── k8s/deployment.yaml        # Deployment + Service Kubernetes (TP 3)
├── tests/
│   ├── test_calculs.py        # tests unitaires
│   └── test_api.py            # tests d'intégration
├── .dockerignore              # fichiers exclus de l'image (TP 2)
├── docker-compose.yml         # API + PostgreSQL (TP 2)
├── Dockerfile                 # recette de l'image (TP 2)
└── requirements.txt           # dépendances Python figées
```

## Lancer en local

```bash
python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
pip install -r requirements.txt
pytest tests/ -v                                     # 13 tests
uvicorn app.main:app --reload                        # http://127.0.0.1:8000/docs
```

## TP 1 — Pipeline CI/CD (GitHub Actions)

Le workflow `.github/workflows/ci.yml` se déclenche à chaque push / Pull Request sur `main` :

| Job | Contenu |
|-----|---------|
| `Lint et tests` | flake8 + pytest avec couverture (seuil 80 %), sur Python 3.11 et 3.12 (matrice) |
| `Déploiement staging` | `needs: test` + `if: github.ref == 'refs/heads/main'` : construit l'image Docker puis simule le déploiement |

## TP 2 — Docker et Docker Compose

```bash
docker build -t tp-api:1.0 .
docker run -p 8000:8000 tp-api:1.0                   # API seule (SQLite dans le conteneur)

docker compose up --build -d                         # API + PostgreSQL
docker compose ps
curl -X POST http://localhost:8000/produits -H "Content-Type: application/json" \
     -d '{"nom": "Clavier", "prix_ht": 50, "stock": 3}'
curl http://localhost:8000/produits
docker compose down                                  # les données restent dans le volume db_data
docker compose down -v                               # supprime aussi le volume
```

## TP 3 — Kubernetes (Minikube)

```bash
minikube start --driver=docker
minikube image load tp-api:1.0                       # rend l'image locale visible par le cluster
kubectl apply -f k8s/deployment.yaml
kubectl get pods,services
minikube service tp-api-service --url

kubectl delete pod <nom-du-pod>                      # auto-réparation : un nouveau pod est recréé
kubectl scale deployment tp-api --replicas=5         # mise à l'échelle
kubectl set env deployment/tp-api APP_VERSION=2.0.0  # rolling update
kubectl rollout undo deployment/tp-api               # retour arrière
```
