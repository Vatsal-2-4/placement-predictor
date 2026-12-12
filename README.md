# Placify AI

Placify is a placement-preparation prototype for students. The current submission uses a React and TypeScript frontend, a FastAPI service, PostgreSQL for accounts and saved progress, and the existing Python scikit-learn models.

> **Academic demo:** The included 1,600-record dataset, company summaries, model predictions, and model metrics are synthetic examples. They are not validated BMSIT placement results and must not be used for hiring, eligibility, or other high-stakes decisions. Use a demo email and do not enter sensitive personal information.

## Stack and deployment

The student workspace uses React, TypeScript, Vite, Tailwind CSS, Lucide and Recharts. FastAPI uses PostgreSQL for preparation progress. The [training notebook](placement_training.ipynb) runs the Pandas, NumPy and scikit-learn pipeline, compares Logistic Regression with XGBoost, and writes Joblib artifacts. The API returns SHAP contributions beside each placement estimate. Import [the Postman collection](Placify.postman_collection.json) to exercise the API.

### Supabase, Render and Vercel

1. Create a Supabase project, enable email/password authentication, and set the Auth Site URL and allowed redirect URLs to your Vercel frontend and local development addresses as needed.
2. Create a Render Blueprint from `render.yaml`. Enter `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, and the Supabase PostgreSQL **session pooler** connection URL as `DATABASE_URL`. Use the `postgresql+psycopg://` scheme and add `sslmode=require`. Before the first deployment, run the migrations and grant the dedicated runtime role as described below. Set `CORS_ORIGINS` to your frontend origin without a trailing slash.
3. Import the repository in Vercel and select `frontend` as the root directory. Set `VITE_API_URL` to the Render HTTPS URL ending in `/api`. Set `VITE_SUPABASE_URL` and `VITE_SUPABASE_PUBLISHABLE_KEY` to the same project used by Render.
4. Open the frontend, register, and confirm your email if required. The API verifies access tokens against Supabase Auth and associates saved data with the Supabase user ID. The demo accounts created before this integration remain separate.

For local Supabase Auth with Docker, set `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` in the root `.env` before starting Compose. Compose still runs the local PostgreSQL service for progress. With these values unset, Compose uses its local demo login. For standalone Vite, put the `VITE_` values in `frontend/.env.local`.

To open the notebook, install `jupyterlab` in the project Python environment, run `jupyter lab` from the project root, and open `placement_training.ipynb`. The notebook retrains and overwrites the demo artifacts in `models/`; restart FastAPI after retraining to reload them.

## Components

- **Frontend:** React, TypeScript, Vite, Lucide icons, custom responsive CSS.
- **API:** FastAPI, Pydantic, SQLAlchemy.
- **Database:** PostgreSQL; accounts, profiles, assessment attempts, and preparation actions persist there.
- **Models:** The model with the best mean validation ROC–AUC serves placement estimates. Ridge Regression serves sample salary estimates.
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

### Presentation account

Start Docker Compose in local auth mode with `SUPABASE_URL` unset. Open [Placify sign-in](http://localhost:5173/#sign-in) and use:

| Email | Password |
| --- | --- |
| `demo-student@example.com` | `PlacifyDemo2026!` |

The first run adds two sample assessment scores and a practice plan, so you can open the placement estimate straight away. Later starts preserve your edits to the account. For a separate local FastAPI setup, run `python -m backend.app.seed_demo` after the migrations using the same database and local auth settings.

For a hosted presentation with Supabase Auth, create and confirm a separate demo account through the hosted signup flow. The local seed runs only with local auth and a local database.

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
python -m alembic -c backend/alembic.ini upgrade head
uvicorn backend.app.main:app --reload --port 8000 --no-access-log
```

3. In a second terminal, in the `frontend` folder:

```powershell
cd frontend
npm install
npm run dev
```

Apply schema migrations before starting FastAPI. Docker Compose does this automatically.

```powershell
python -m alembic -c backend/alembic.ini upgrade head
```

For Supabase, run migrations with an owner connection via `MIGRATION_DATABASE_URL`. The baseline keeps existing rows and enables row-level security. Run `backend/migrations/runtime_role.sql` as the owner, create a dedicated non-owner login, and grant it `placify_api`. Use that login in the runtime `DATABASE_URL`. The API enforces per-student access. Run migrations separately before deploying to Render so the running API does not need owner credentials.

## Review the quiz bank with Qwen

With [Ollama](https://ollama.com/) running locally and the backend Python dependencies installed, run these commands from the repository root. Use a small sample first to check the quality of the suggestions.

```powershell
ollama pull qwen3:4b
python review_quiz_with_qwen.py --limit 8 --output quiz-review-sample.json
python review_quiz_with_qwen.py --output quiz-review.json
```

The report lists suggested edits by section and question position. Its source hash identifies the version of the bank reviewed. Duplicate checks are limited to each batch. Review each suggestion before editing `backend/quiz_data.json`. The script sends only the question bank to the local Ollama endpoint.

## Model files

The API loads trained artifacts from `models/`. `train_models.py` trains the XGBoost placement classifier from `data/student_placement/train.csv`, evaluates it against the separate `test.csv`, and refreshes the Ridge salary estimator from the project’s synthetic `data/placement_data.csv`. To regenerate the artifacts, install the Python requirements and run:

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
├── data/placement_data.csv         # Synthetic cohort and sample salary data
├── data/student_placement/         # Supplied classifier train/test CSV files
├── models/                         # Trained artifacts and evaluation metrics
├── docker-compose.yml
├── prd.md
└── design.md
```

`app.py` is the original Streamlit prototype retained as a reference. The React/FastAPI application is the primary submission entry point.


## Verify a deployed student journey

Run the unit checks from the repository root with the backend Python dependencies installed. The frontend tests use Node 24.

```powershell
python -m unittest discover -s tests -v
npm --prefix frontend test
npm --prefix frontend run build
```

Use two disposable, confirmed Supabase accounts. Set `PLACIFY_API_URL` to the Render API URL ending in `/api`, plus `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY`, then run `python verify_student_journey.py`. The script prompts for credentials, creates a sample attempt and plan action, and checks scoring, repeat submission, fresh sign-in persistence, and isolation between accounts.

For a disposable local PostgreSQL database, set `PLACIFY_API_URL=http://127.0.0.1:8000/api` and `PLACIFY_VERIFY_LOCAL_DEMO=1`. With the local demo login enabled, the script creates two temporary test accounts and also checks prediction and SHAP output.

On the Vercel frontend, register a demo account and follow its confirmation link if required. Answer some assessment questions, switch sections, reload, and return to the assessment to check the draft. Submit the assessment, add a missed topic to the plan, sign out, and sign back in to check that Home and the plan show the saved action.
