# job-market-warehouse 🗄️

> Sous-projet de [job-market-analyzer](https://github.com/liwalche638-ui/job-market-analyzer)  
> Data warehouse PostgreSQL pour stocker et normaliser les offres d'emploi tech françaises.  
> Schéma en étoile, déduplication automatique, Docker-first.

[![Python](https://img.shields.io/badge/python-3.12-blue)](https://python.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791)](https://postgresql.org)
[![Docker](https://img.shields.io/badge/docker-ready-2496ED)](https://docker.com)
[![Tests](https://img.shields.io/badge/tests-25%20passed-brightgreen)]()
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

---

## Rôle dans le pipeline

```
job-market-scraper   →   job-market-warehouse   →   job-market-dbt   →   job-market-pipeline
Collecte les offres       Stocke en PostgreSQL       Transforme           Orchestre (Airflow)
                                (ici)
```

Ce projet est la **deuxième brique** du pipeline. Il lit les fichiers JSON produits par
[job-market-scraper](https://github.com/liwalche638-ui/job-market-scraper),
normalise les données et les charge dans PostgreSQL.
Ces tables sont ensuite transformées par [job-market-dbt](https://github.com/liwalche638-ui/job-market-dbt).

---

## Pourquoi ce projet ?

Les fichiers JSON bruts du scraper contiennent des données non normalisées :
- `"Data Engineer H/F"` et `"Data Engineer F/H"` sont le même poste
- `"Paris - 75"` et `"Paris 10e - 75"` sont la même ville
- `"Sopra Steria"` peut apparaître dans 10 offres — inutile de la stocker 10 fois

Ce projet résout ces problèmes avec :

- **Schéma en étoile** — `jobs` (faits) + `companies`, `locations` (dimensions)
- **Normalisation** — nettoyage des titres, slugification des entreprises, parsing des villes
- **Déduplication** — `ON CONFLICT (url) DO NOTHING` — une URL = une offre
- **Airflow-compatible** — `argparse` isolé dans `main.py`, jamais dans le loader

---

## Stack technique

| Couche | Technologie |
|---|---|
| Langage | Python 3.12 |
| Base de données | PostgreSQL 16 |
| Driver | psycopg2-binary |
| Tests | pytest |
| Infrastructure | Docker, docker compose, Makefile |

---

## Installation rapide

**Prérequis :** Docker uniquement.

```bash
# 1. Cloner le repo
git clone https://github.com/liwalche638-ui/job-market-warehouse
cd job-market-warehouse

# 2. Copier les variables d'environnement
cp .env.example .env

# 3. Builder l'image
make build

# 4. Démarrer PostgreSQL
make up

# 5. Initialiser le schéma
make init-db

# 6. Copier les JSON depuis job-market-scraper
cp ../job-market-scraper/data/raw/*.json data/raw/

# 7. Charger les données
make load
```

---

## Installation locale (sans Docker)

```bash
# Créer et activer le venv
python3 -m venv .venv
source .venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt

# Initialiser le schéma
python -m app.main --init-db

# Charger les données
python -m app.main
```

---

## Commandes disponibles

```bash
# Docker
make build                                  # Builder l'image Docker
make up                                     # Démarrer PostgreSQL
make down                                   # Arrêter les services
make logs                                   # Suivre les logs du loader

# Base de données
make init-db                                # Créer les tables
make psql                                   # Ouvrir une session psql
make load                                   # Charger tous les JSON de data/raw/
make load-file FILE=data/raw/jobs.json      # Charger un fichier spécifique

# Tests
make test                                   # Tests dans Docker
make test-local                             # Tests en local

# Utils
make clean                                  # Supprimer containers et volumes
make help                                   # Toutes les commandes
```

---

## Paramètres disponibles

| Paramètre | Défaut | Description |
|---|---|---|
| `--file` | `None` | Fichier JSON spécifique à charger |
| `--data-dir` | `data/raw` | Dossier contenant les JSON |
| `--init-db` | `False` | Initialiser le schéma puis quitter |

```bash
# Exemples
python -m app.main                                           # Charger tout data/raw/
python -m app.main --file data/raw/jobs_hellowork.json       # Fichier spécifique
python -m app.main --init-db                                 # Créer les tables seulement
```

---

## Schéma de la base

```
companies                    locations
─────────────────            ──────────────────────
id   SERIAL PK               id         SERIAL PK
name TEXT                    raw        TEXT UNIQUE
slug TEXT UNIQUE             city       TEXT
                             department TEXT
                             country    TEXT
        ↑                          ↑
        └──────── jobs ────────────┘
                  ──────────────────────
                  id              SERIAL PK
                  source          TEXT
                  url             TEXT UNIQUE
                  title           TEXT
                  title_clean     TEXT
                  company_id      FK → companies
                  location_id     FK → locations
                  contract_type   TEXT
                  raw_salary_text TEXT
                  scraped_at      TIMESTAMPTZ
```

---

## Normalisation des données

```
Données brutes (JSON)              Données normalisées (PostgreSQL)
──────────────────────             ────────────────────────────────
"Data Engineer H/F"          →     title_clean  = "Data Engineer"
"Approach People Recruitment" →     slug         = "approach-people-recruitment"
"Paris 10e - 75"             →     city         = "Paris", department = "75"
"cdi"                        →     contract_type = "CDI"
```

---

## Architecture

```
job-market-warehouse/
├── app/
│   ├── main.py                  # Point d'entrée CLI + orchestration
│   ├── loader/
│   │   ├── loader.py            # Charge les JSON en PostgreSQL
│   │   └── normalizer.py        # Nettoyage et normalisation (fonctions pures)
│   └── utils/
│       └── db.py                # Connexion PostgreSQL
├── sql/
│   └── 01_schema.sql            # Création des tables et index
├── tests/
│   └── test_normalizer.py       # 25 tests unitaires — sans base de données
├── data/
│   └── raw/                     # JSON entrants (gitignorés)
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── conftest.py
├── .env.example
└── requirements.txt
```

---

## Tests

| Fichier | Type | Base de données | Durée | Tests |
|---|---|---|---|---|
| `test_normalizer.py` | Unitaires | ❌ | ~0.05s | 25 |

```
tests/test_normalizer.py::TestCleanTitle::test_removes_hf             PASSED
tests/test_normalizer.py::TestCleanTitle::test_removes_fh             PASSED
tests/test_normalizer.py::TestCleanTitle::test_removes_parentheses_hf PASSED
tests/test_normalizer.py::TestCleanTitle::test_preserves_seniority    PASSED
tests/test_normalizer.py::TestCleanTitle::test_none_returns_none      PASSED
tests/test_normalizer.py::TestNormalizeTitle::test_data_engineer      PASSED
tests/test_normalizer.py::TestNormalizeTitle::test_senior_data_engineer PASSED
tests/test_normalizer.py::TestNormalizeTitle::test_data_scientist      PASSED
tests/test_normalizer.py::TestNormalizeTitle::test_analytics_engineer  PASSED
tests/test_normalizer.py::TestNormalizeTitle::test_unknown_returns_other PASSED
tests/test_normalizer.py::TestNormalizeTitle::test_none_returns_other  PASSED
tests/test_normalizer.py::TestSlugify::test_simple                    PASSED
tests/test_normalizer.py::TestSlugify::test_spaces                    PASSED
tests/test_normalizer.py::TestSlugify::test_special_chars             PASSED
tests/test_normalizer.py::TestSlugify::test_uppercase                 PASSED
tests/test_normalizer.py::TestSlugify::test_empty                     PASSED
tests/test_normalizer.py::TestParseLocation::test_simple_paris        PASSED
tests/test_normalizer.py::TestParseLocation::test_paris_arrondissement PASSED
tests/test_normalizer.py::TestParseLocation::test_lyon                PASSED
tests/test_normalizer.py::TestParseLocation::test_france_no_dept      PASSED
tests/test_normalizer.py::TestParseLocation::test_none                PASSED
tests/test_normalizer.py::TestNormalizeContract::test_cdi             PASSED
tests/test_normalizer.py::TestNormalizeContract::test_cdi_lowercase   PASSED
tests/test_normalizer.py::TestNormalizeContract::test_freelance       PASSED
tests/test_normalizer.py::TestNormalizeContract::test_none            PASSED
```

---

## Résultats

*Données chargées — 5 fichiers JSON depuis job-market-scraper*

**32 offres uniques en base** avec :
- 26 entreprises distinctes
- 8 localisations distinctes
- 0 doublons — déduplication par URL

```sql
-- Requêtes analytiques exemples

-- Top recruteurs
SELECT c.name, count(*) as nb_offres
FROM jobs j JOIN companies c ON j.company_id = c.id
GROUP BY c.name ORDER BY nb_offres DESC LIMIT 5;

-- Répartition par ville
SELECT l.city, count(*) as nb_offres
FROM jobs j JOIN locations l ON j.location_id = l.id
GROUP BY l.city ORDER BY nb_offres DESC;
```

---

## Voir aussi

- [job-market-analyzer](https://github.com/liwalche638-ui/job-market-analyzer) — projet principal (vue d'ensemble)
- [job-market-scraper](https://github.com/liwalche638-ui/job-market-scraper) — collecte des offres
- [job-market-dbt](https://github.com/liwalche638-ui/job-market-dbt) — transformations analytiques
- [job-market-pipeline](https://github.com/liwalche638-ui/job-market-pipeline) — orchestration Airflow

---

## Licence

MIT