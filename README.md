# Rating Model Optimization & Serving System

A Docker Desktop–friendly system for optimizing, serving, and monitoring credit rating models with versioning, backtesting, and A/B testing.

## Features

- Multiple optimization approaches (extendable): GA / Bayesian / PSO (depending on your `production_system.py` implementation)
- Model versioning + registry storage
- A/B testing framework (traffic split / winner selection)
- Backtesting / historical performance tracking
- REST API (FastAPI) for scoring / model serving
- Dashboard (Streamlit) for monitoring and visibility
- Monitoring stack: Prometheus + Grafana
- Persistent storage via Docker volumes + mounted folders

## Prerequisites

- Docker Desktop installed + running
- Git installed
- VS Code (optional, recommended)

## Project Layout (Repo Root)

Your repo root should contain (same level):

- `Dockerfile`
- `docker-compose.yml`
- `requirements.txt`
- `.env.example`
- `.dockerignore`
- `init_db.sql`
- `prometheus.yml`
- `README.md`
- `production_system.py`
- `dashboard_app.py`

Runtime folders (local, not committed to git):
- `data/`
- `models/`
- `logs/`
- `backtest_results/`

Example:
rating-model-system/
├─ Dockerfile
├─ docker-compose.yml
├─ requirements.txt
├─ .env.example
├─ .dockerignore
├─ init_db.sql
├─ prometheus.yml
├─ README.md
├─ production_system.py
├─ dashboard_app.py
├─ data/
├─ models/
├─ logs/
└─ backtest_results/


## GitHub-first workflow (recommended)

### 1) Clone your GitHub repo

```bash
git clone <your-repo-url>
cd rating-model-system