# Placify AI

Placify is a placement-preparation prototype for students. The current submission uses a React and TypeScript frontend, a FastAPI service, PostgreSQL for accounts and saved progress, and the existing Python scikit-learn models.

> **Academic demo:** The included 1,600-record dataset, company summaries, model predictions, and model metrics are synthetic examples. They are not validated BMSIT placement results and must not be used for hiring, eligibility, or other high-stakes decisions. Use a demo email and do not enter sensitive personal information.

## Stack

- **Frontend:** React, TypeScript, Vite, Lucide icons, custom responsive CSS.
- **API:** FastAPI, Pydantic, SQLAlchemy.
- **Database:** PostgreSQL; accounts, profiles, assessment attempts, and preparation actions persist there.
- **Models:** Existing Logistic Regression placement classifier and Ridge Regression salary model, loaded by the Python API.
- **Data tools:** Pandas, NumPy, scikit-learn, Joblib, Plotly is retained in the legacy Streamlit demo.

## Features

- Email/password registration and login with hashed passwords and expiring signed session tokens.
- Student profile saved in PostgreSQL and reused by the predictor.
- Technical and communication practice assessments with question review and saved attempt history.
- Personal preparation actions with completion state saved in PostgreSQL.
- Overview metrics, department placement chart, skill coverage, sample company insights, cohort support summary, and model metrics.
- Synthetic-data notices beside the features that use demonstration records.

## Run with Docker Compose

Install Docker Desktop, then run from this folder:

```powershell
docker compose up --build
```

Open the frontend at [http://localhost:5173](http://localhost:5173). The API documentation is at [http://localhost:8000/docs](http://localhost:8000/docs). PostgreSQL data is kept in the `placify-postgres` Docker volume.

To stop the application, press `Ctrl+C` and run:

```powershell
docker compose down
```

The local Compose credentials and JWT secret are for a classroom demo only. Replace them and use a managed secret store before any hosted deployment.

## Run services separately

Requirements: Python 3.12+, Node.js 20+, and PostgreSQL 16+.

1. Create a PostgreSQL database named `placify` and a user with permission to create tables.
2. In PowerShell, from this folder, configure the API environment and install Python packages:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:DATABASE_URL="postgresql+psycopg://placify:YOUR_PASSWORD@localhost:5432/placify"
$env:JWT_SECRET="replace-this-with-a-long-random-secret"
$env:CORS_ORIGINS="http://localhost:5173"
uvicorn backend.app.main:app --reload --port 8000
```

3. In a second terminal, in the `frontend` folder:

```powershell
cd frontend
npm install
npm run dev
```

The app creates its prototype database tables on API startup. For a production service, replace this with reviewed schema migrations and institution-approved authentication and data controls.

## Model files

The API loads the existing artifacts from `models/` and data from `data/`. If artifacts need to be regenerated, install the Python requirements and run:

```powershell
python train_models.py
```

Only load trusted Joblib model artifacts. Never accept uploaded model files from users.

## Project layout

```text
Placify_AI_Final/
├── backend/
│   ├── app/main.py
│   ├── quiz_data.json
│   ├── Dockerfile
│   ├── requirements.txt
│   └── requirements-lock.txt
├── frontend/
│   ├── src/App.tsx
│   ├── src/api.ts
│   └── package.json
├── data/placement_data.csv
├── models/                         # Existing trained artifacts and metrics
├── docker-compose.yml
├── prd.md
└── design.md
```

`app.py` is the original Streamlit prototype retained as a reference. The React/FastAPI application is the primary submission entry point.
