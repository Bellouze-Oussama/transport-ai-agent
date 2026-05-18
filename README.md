# Transport AI Agent

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

> Agent IA autonome pour la gestion de flotte de transport.
> Architecture ReAct (Reasoning + Acting) avec LLM Groq, base ERP SQLite, et APIs temps reel (GPS, meteo, geocodage).

## Pourquoi ce projet

La logistique transport est un cas d'usage ideal pour les agents IA : decisions multi-criteres, donnees temps reel (GPS, meteo), exceptions a gerer (retards, ruptures chaine du froid), communication multi-canal (chauffeurs, clients).

Ce projet implemente un agent qui :

- analyse une requete en langage naturel (ex: *"Pourquoi LIV-005 est en retard ?"*)
- choisit lui-meme les outils a appeler (recuperer livraison, position GPS, meteo, itineraire alternatif)
- raisonne en boucle Thought -> Action -> Observation jusqu'a une reponse finale

L'objectif est de demontrer un pattern d'agent moderne **sans dependre d'un framework agent** (LangChain Agents, CrewAI, etc.) : tout est ecrit a la main pour comprendre le mecanisme de fond.

## Fonctionnalites

| Fonctionnalite | Statut | Description |
| --- | --- | --- |
| Agent ReAct | OK | Boucle Thought-Action-Observation custom |
| LLM Groq (cloud) | OK | Llama 3.3 70B via console.groq.com (free tier) |
| LLM Ollama (local) | Roadmap | Fallback Mistral local sans cloud |
| Base ERP SQLite | OK | Livraisons, chauffeurs, GPS, alertes |
| Calcul itineraire reel | OK | OpenRouteService (distance + duree) |
| Meteo temps reel | OK | OpenMeteo (gratuit, sans cle) |
| Geocodage | OK | Nominatim (gratuit, sans cle) |
| Alertes temperature / retards | OK | Scan automatique de la flotte |
| Notifications email | OK | SMTP Gmail (App Password) |
| Notifications WhatsApp | Roadmap | Structure Twilio en place |
| Dashboard | OK | Visualisation Streamlit |

## Architecture

```
                   +----------------------------+
                   |   Utilisateur (CLI / UI)   |
                   +-------------+--------------+
                                 |
                                 v
                   +----------------------------+
                   |   TransportAgent (ReAct)   |
                   |   Thought -> Action -> Obs |
                   +-------------+--------------+
                                 |
        +------------------------+------------------------+
        |                        |                        |
        v                        v                        v
+----------------+      +----------------+      +-------------------+
| LLM (Groq API) |      |  SQLite (ERP)  |      |   APIs externes   |
| Llama 3.3 70B  |      |  livraisons    |      | - OpenRouteService|
|                |      |  chauffeurs    |      | - OpenMeteo       |
|                |      |  positions GPS |      | - Nominatim       |
+----------------+      +----------------+      +-------------------+
```

L'agent ne genere pas directement la reponse : il **decide quels outils appeler**, recolte les observations, et synthetise une reponse finale sur la base du contexte accumule.

## Stack technique

| Domaine | Technologie |
| --- | --- |
| Langage | Python 3.10+ |
| LLM | Groq API (Llama 3.3 70B) |
| Pattern agent | ReAct (custom, sans framework agent) |
| Base de donnees | SQLite |
| APIs | OpenRouteService, OpenMeteo, Nominatim |
| Notifications | SMTP (Gmail), Twilio (structure) |
| UI | Streamlit (dashboard) |
| CLI | argparse |

## Installation

### Prerequis

- Python 3.10 ou superieur
- Une cle API Groq (gratuite : https://console.groq.com/keys)
- Une cle API OpenRouteService (gratuite : https://openrouteservice.org/dev/#/signup)
- Optionnel : un App Password Gmail pour les notifications email

### Mise en place

```bash
git clone https://github.com/Bellouze-Oussama/transport-ai-agent.git
cd transport-ai-agent

python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt

# Copier le template et remplir tes cles
cp .env.example .env
# (editer .env avec tes vraies cles)

# Initialiser la base de donnees avec des donnees de test
python database/seed_data.py

# Verifier que tout fonctionne
python test_groq.py
```

## Usage

### Mode interactif

```bash
python -m src.main
```

```
> stats
STATISTIQUES DE LA FLOTTE:
   Total livraisons: 12
   En cours: 5
   En retard: 2
   Livrees: 4

> info LIV-001
Livraison: LIV-001
   Chauffeur: Karim Benali
   Trajet: Alger -> Oran
   Statut: en_cours
   Temperature: 4C (requis: 4C)
   ...

> chat Pourquoi LIV-005 est-elle en retard ?
[L'agent raisonne, appelle les outils necessaires, et synthetise une reponse]
```

### Mode commande directe

```bash
python -m src.main stats
python -m src.main list
python -m src.main info LIV-001
python -m src.main monitor
python -m src.main chat "Quelle est la meteo sur le trajet de LIV-003 ?"
```

### Dashboard Streamlit

```bash
streamlit run dashboard.py
```

## Commandes disponibles

| Commande | Description |
| --- | --- |
| `stats` | Statistiques globales de la flotte |
| `list` | Toutes les livraisons |
| `info <ID>` | Detail d'une livraison (ex: `info LIV-001`) |
| `alertes` | Alertes actives (temperature, retards) |
| `history` | Historique des actions de l'agent |
| `monitor` | Scan automatique complet |
| `chat <requete>` | Analyse IA d'une requete en langage naturel |

## Outils de l'agent

L'agent dispose de 11 outils qu'il peut appeler dynamiquement :

| Outil | Role |
| --- | --- |
| `get_livraison_info` | Detail d'une livraison |
| `get_all_livraisons` | Liste de toutes les livraisons |
| `get_chauffeur_position` | Position GPS du chauffeur |
| `update_livraison_statut` | Change le statut d'une livraison |
| `get_alertes` | Alertes actives |
| `get_stats` | Statistiques de flotte |
| `get_historique_agent` | Historique des actions |
| `analyser_departement` | Pre-analyse d'un trajet |
| `get_meteo_livraison` | Meteo sur le trajet |
| `geocoder_adresse` | Adresse -> coordonnees GPS |
| `calculer_distance_itineraire` | Distance et duree reelles |

Voir [`src/tools.py`](src/tools.py) pour le detail.

## Structure du projet

```
transport-ai-agent/
|-- src/
|   |-- main.py              # Point d'entree CLI
|   |-- agent.py             # TransportAgent (boucle ReAct)
|   |-- tools.py             # Registre des outils
|   |-- llm_client.py        # Client Groq
|   |-- db_client.py         # Acces SQLite
|   |-- config.py            # Chargement config
|   |-- apis/
|   |   |-- geocoding.py     # Nominatim
|   |   |-- routing.py       # OpenRouteService
|   |   `-- weather.py       # OpenMeteo
|   `-- utils/
|       |-- notifications.py # Email / WhatsApp
|       |-- logger.py
|       |-- formatter.py
|       `-- config.py
|-- database/
|   |-- schema.sql           # Schema SQLite
|   |-- seed_data.py         # Donnees de test
|   `-- erp.db               # Base SQLite
|-- dashboard.py             # UI Streamlit
|-- requirements.txt
|-- .env.example
`-- README.md
```

## Configuration

Toutes les cles et parametres sont dans le fichier `.env` (voir `.env.example`).

| Variable | Obligatoire | Description |
| --- | --- | --- |
| `GROQ_API_KEY` | Oui | Cle Groq (gsk_...) |
| `OPENROUTESERVICE_API_KEY` | Oui | Cle OpenRouteService |
| `GROQ_MODEL` | Non | Par defaut : `llama-3.3-70b-versatile` |
| `AGENT_MAX_ITERATIONS` | Non | Limite des boucles ReAct (defaut: 5) |
| `AGENT_TEMPERATURE` | Non | Temperature LLM (defaut: 0.7) |
| `SMTP_USER` / `SMTP_PASSWORD` | Non | Pour notifications email |

## Roadmap

- [ ] Support Ollama (LLM local) en plus de Groq
- [ ] Notifications WhatsApp via Twilio (sandbox)
- [ ] Tests unitaires (pytest)
- [ ] Dockerfile + docker-compose
- [ ] Deploiement demo (HF Spaces ou Streamlit Cloud)
- [ ] Re-routage automatique en cas de bouchon detecte
- [ ] Support multi-tenant (plusieurs societes)

## License

MIT
