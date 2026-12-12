from __future__ import annotations

import json
import hashlib
import logging
import os
import random
from time import perf_counter
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from uuid import UUID
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Any

import joblib
import jwt
import pandas as pd
import numpy as np
from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request as ApiRequest
from fastapi.middleware.cors import CORSMiddleware
from pwdlib import PasswordHash
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, create_engine, select, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker
from backend.app.modeling import MODEL_INPUT_COLUMNS, prepare_model_features

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "placement_data.csv"
PLACEMENT_MODEL_DATA_PATH = ROOT / "data" / "student_placement" / "train.csv"
MODELS_PATH = ROOT / "models"
QUESTIONS_PATH = Path(__file__).resolve().parent.parent / "quiz_data.json"
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://placify:placify@localhost:5432/placify")
JWT_SECRET = os.getenv("JWT_SECRET")
SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY", "")
LOCAL_AUTH = not SUPABASE_URL and bool(JWT_SECRET)
JWT_ALGORITHM = "HS256"

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
password_hash = PasswordHash.recommended()


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    profile: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class AssessmentAttempt(Base):
    __tablename__ = "assessment_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    kind: Mapped[str] = mapped_column(String(30), index=True)
    score: Mapped[int] = mapped_column(Integer)
    total: Mapped[int] = mapped_column(Integer)
    difficulty: Mapped[str | None] = mapped_column(String(30))
    topic_scores: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class AssessmentReceipt(Base):
    __tablename__ = "assessment_receipts"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    submission_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    result: Mapped[dict[str, Any]] = mapped_column(JSONB)


class PlanAction(Base):
    __tablename__ = "plan_actions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    text: Mapped[str] = mapped_column(String(300))
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    topic: Mapped[str | None] = mapped_column(String(120))
    attempt_id: Mapped[int | None] = mapped_column(ForeignKey("assessment_attempts.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class RegisterRequest(Credentials):
    name: str = Field(min_length=2, max_length=120)


class ProfileInput(BaseModel):
    department: str
    gender: str
    degree: str
    cgpa: float = Field(ge=4.5, le=9.8)
    tenth: float = Field(ge=45, le=100)
    twelfth: float = Field(ge=45, le=100)
    backlogs: int = Field(ge=0, le=3)
    internships: int = Field(ge=0, le=3)
    projects: int = Field(ge=1, le=6)
    certifications: int = Field(ge=0, le=10)
    aptitude: float = Field(ge=35, le=100)
    communication: float = Field(ge=0, le=100)
    technical: float = Field(ge=0, le=100)
    soft_skills: int = Field(ge=1, le=10)
    skills: list[str] = Field(default_factory=list)


class AssessmentSubmission(BaseModel):
    answers: list[int]
    question_ids: list[int] = Field(default_factory=list)
    submission_id: UUID | None = None


class PlanActionInput(BaseModel):
    text: str = Field(min_length=3, max_length=300)
    attempt_id: int | None = None
    topic: str | None = Field(default=None, max_length=120)


class PlanActionUpdate(BaseModel):
    completed: bool


@lru_cache
def get_data() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH)


@lru_cache
def get_model_data() -> pd.DataFrame:
    return pd.read_csv(PLACEMENT_MODEL_DATA_PATH)


@lru_cache
def get_models() -> tuple[Any, Any]:
    return joblib.load(MODELS_PATH / "placement_model.joblib"), joblib.load(MODELS_PATH / "salary_model.joblib")


@lru_cache
def placement_explainer():
    import shap

    pipeline, _ = get_models()
    transform = pipeline.named_steps["preprocess"]
    estimator = pipeline.named_steps["model"]
    training_rows = get_model_data()[MODEL_INPUT_COLUMNS].sample(64, random_state=42)
    engineered_rows = pipeline.named_steps["features"].transform(training_rows)
    background = np.asarray(transform.transform(engineered_rows))
    if get_metrics().get("placement_model") == "XGBoost":
        return shap.TreeExplainer(estimator, background)
    return shap.LinearExplainer(estimator, background)


def placement_factors(pipeline, row: pd.DataFrame) -> list[dict[str, Any]]:
    transform = pipeline.named_steps["preprocess"]
    engineered_row = pipeline.named_steps["features"].transform(row)
    values = placement_explainer()(np.asarray(transform.transform(engineered_row))).values[0]
    factors: dict[str, float] = {}
    category_prefixes = {"Gender_": "Gender", "Degree_": "Degree", "Branch_": "Branch"}
    feature_labels = {
        "Academic_Strength": "Academic strength",
        "Experience_Score": "Experience score",
        "Skill_Power": "Skill power",
        "Risk_Score": "Risk score",
    }
    for name, value in zip(transform.get_feature_names_out(), values):
        feature = feature_labels.get(name, name)
        for prefix, category in category_prefixes.items():
            if name.startswith(prefix):
                feature = f"{category}: {name[len(prefix):]}"
                break
        factors[feature] = factors.get(feature, 0.0) + float(value)
    return [
        {"feature": key.replace("_", " "), "contribution": round(value, 3)}
        for key, value in sorted(factors.items(), key=lambda item: abs(item[1]), reverse=True)[:5]
    ]


@lru_cache
def get_metrics() -> dict[str, Any]:
    return json.loads((MODELS_PATH / "metrics.json").read_text(encoding="utf-8"))


@lru_cache
def model_provenance() -> dict[str, Any]:
    metrics = get_metrics()
    return {
        "placement_model": metrics.get("placement_model", "Placement classifier"),
        "placement_dataset": metrics.get("dataset_type", "Synthetic demonstration data"),
        "placement_version": hashlib.sha256((MODELS_PATH / "placement_model.joblib").read_bytes()).hexdigest(),
        "salary_model": "Ridge Regression",
        "salary_dataset": metrics.get("salary_dataset_type", "Synthetic demonstration data"),
        "salary_version": hashlib.sha256((MODELS_PATH / "salary_model.joblib").read_bytes()).hexdigest(),
    }


@lru_cache
def get_questions() -> dict[str, list]:
    return json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))


def get_db():
    with SessionLocal() as db:
        yield db


def create_token(user: User) -> str:
    expires = datetime.now(timezone.utc) + timedelta(days=7)
    return jwt.encode({"sub": str(user.id), "exp": expires}, JWT_SECRET, algorithm=JWT_ALGORITHM)


def user_from_token(token: str, db: Session) -> User:
    if SUPABASE_URL:
        request = Request(f"{SUPABASE_URL}/auth/v1/user", headers={
            "apikey": SUPABASE_KEY, "Authorization": f"Bearer {token}",
        })
        try:
            with urlopen(request, timeout=8) as response:
                identity = json.load(response)
            subject = str(UUID(identity["id"]))
        except HTTPError as error:
            code = 401 if error.code in (401, 403) else 503
            raise HTTPException(code, "Could not verify your Supabase session.") from error
        except (URLError, TimeoutError, ValueError, KeyError) as error:
            raise HTTPException(503, "Supabase Auth is temporarily unavailable.") from error

        # A provider-scoped key keeps legacy demo accounts separate.
        account_key = f"{subject}@supabase.invalid"
        name = str((identity.get("user_metadata") or {}).get("name") or "Student")[:120]
        statement = insert(User).values(email=account_key, name=name, password_hash="supabase")
        statement = statement.on_conflict_do_nothing(index_elements=[User.email])
        user = db.scalar(select(User).where(User.email == account_key))
        if user is None:
            db.execute(statement)
            db.commit()
            user = db.scalar(select(User).where(User.email == account_key))
        return user
    if not LOCAL_AUTH:
        raise HTTPException(503, "Authentication is not configured.")
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise HTTPException(status_code=401, detail="Your session has expired. Please sign in again.")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="Account not found. Please sign in again.")
    return user


def authenticated_user(db: Annotated[Session, Depends(get_db)], authorization: Annotated[str | None, Header()] = None) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Please sign in to continue.")
    return user_from_token(authorization[7:], db)


UserDep = Annotated[User, Depends(authenticated_user)]
DbDep = Annotated[Session, Depends(get_db)]

@asynccontextmanager
async def lifespan(_: FastAPI):
    if SUPABASE_URL and not SUPABASE_KEY:
        raise RuntimeError("Set SUPABASE_PUBLISHABLE_KEY when configuring Supabase Auth.")
    yield
    engine.dispose()


app = FastAPI(title="Placify API", version="1.0.0", description="Placement preparation prototype API; demo data is synthetic.", lifespan=lifespan)


@app.middleware("http")
async def log_request(request: ApiRequest, call_next):
    started = perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        route = request.scope.get("route")
        logging.getLogger("uvicorn.error").info(
            "method=%s route=%s status=%s duration_ms=%.1f",
            request.method, getattr(route, "path", "unmatched"), status, (perf_counter() - started) * 1000,
        )
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "data": "synthetic demonstration data"}


@app.post("/api/auth/register")
def register(payload: RegisterRequest, db: DbDep) -> dict[str, Any]:
    if not LOCAL_AUTH:
        raise HTTPException(404, "Use Supabase to register.")
    email = payload.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    user = User(email=email, name=payload.name.strip(), password_hash=password_hash.hash(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"token": create_token(user), "user": {"id": user.id, "email": user.email, "name": user.name}}


@app.post("/api/auth/login")
def login(payload: Credentials, db: DbDep) -> dict[str, Any]:
    if not LOCAL_AUTH:
        raise HTTPException(404, "Use Supabase to sign in.")
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if not user or not password_hash.verify(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Email or password is incorrect.")
    return {"token": create_token(user), "user": {"id": user.id, "email": user.email, "name": user.name}}


@app.get("/api/auth/me")
def me(user: UserDep) -> dict[str, Any]:
    return {"id": user.id, "email": user.email, "name": user.name}


@app.get("/api/meta")
def meta() -> dict[str, Any]:
    model_data = get_model_data()
    return {
        "departments": sorted(get_data().department.unique().tolist()),
        "branches": sorted(model_data.Branch.unique().tolist()),
        "genders": sorted(model_data.Gender.unique().tolist()),
        "degrees": sorted(model_data.Degree.unique().tolist()),
        "skills": ["Python", "Java", "SQL", "Machine Learning", "Web Development", "Cloud", "Data Analytics"],
        "notice": "The placement classifier uses the supplied student placement dataset; cohort insights remain synthetic examples.",
    }


@app.get("/api/overview")
def overview() -> dict[str, Any]:
    df = get_data()
    placed = df[df.placed == 1]
    departments = df.groupby("department").placed.mean().mul(100).round(1).rename("rate").reset_index().to_dict(orient="records")
    years = df.groupby("year").placed.mean().mul(100).round(1).rename("rate").reset_index().to_dict(orient="records")
    return {"records": len(df), "placement_rate": round(float(df.placed.mean() * 100), 1), "average_package": round(float(placed.salary_lpa.mean()), 2), "highest_package": round(float(df.salary_lpa.max()), 2), "departments": departments, "years": years, "synthetic": True}


def assessment_scores(db: Session, user_id: int) -> dict[str, float | None]:
    scores = {}
    for kind in ("technical", "communication"):
        attempt = db.scalar(
            select(AssessmentAttempt)
            .where(AssessmentAttempt.user_id == user_id, AssessmentAttempt.kind == kind)
            .order_by(AssessmentAttempt.created_at.desc(), AssessmentAttempt.id.desc())
            .limit(1)
        )
        scores[kind] = round(attempt.score / attempt.total * 100, 1) if attempt else None
    return scores


@app.get("/api/progress")
def progress(user: UserDep, db: DbDep) -> dict[str, Any]:
    profile = db.get(StudentProfile, user.id)
    attempts = db.scalars(select(AssessmentAttempt).where(AssessmentAttempt.user_id == user.id).order_by(AssessmentAttempt.created_at.desc()).limit(10)).all()
    actions = db.scalars(select(PlanAction).where(PlanAction.user_id == user.id).order_by(PlanAction.created_at.desc())).all()
    return {"assessment_scores": assessment_scores(db, user.id), "profile": profile.profile if profile else None, "attempts": [{"id": a.id, "kind": a.kind, "score": a.score, "total": a.total, "percent": round(a.score / a.total * 100, 1), "topic_scores": a.topic_scores, "difficulty": a.difficulty, "created_at": a.created_at.isoformat()} for a in attempts], "actions": [serialize_action(a) for a in actions]}


@app.put("/api/profile")
def save_profile(payload: ProfileInput, user: UserDep, db: DbDep) -> dict[str, Any]:
    model_data = get_model_data()
    if payload.department not in model_data.Branch.unique():
        raise HTTPException(status_code=422, detail="Choose a branch from the list.")
    if payload.gender not in model_data.Gender.unique() or payload.degree not in model_data.Degree.unique():
        raise HTTPException(status_code=422, detail="Choose a gender and degree from the available options.")
    profile = db.get(StudentProfile, user.id)
    if not profile:
        profile = StudentProfile(user_id=user.id, profile=payload.model_dump())
    else:
        profile.profile = payload.model_dump()
    db.add(profile)
    db.commit()
    return {"profile": profile.profile}


def model_row(profile: ProfileInput) -> pd.DataFrame:
    skill_columns = {"Python": "python", "Java": "java", "SQL": "sql", "Machine Learning": "ml", "Web Development": "web_development", "Cloud": "cloud", "Data Analytics": "data_analytics"}
    row = {"department": profile.department, "cgpa": profile.cgpa, "tenth_pct": profile.tenth, "twelfth_pct": profile.twelfth, "backlogs": profile.backlogs, "internships": profile.internships, "projects": profile.projects, "certifications": profile.certifications, "aptitude_score": profile.aptitude, "communication_score": profile.communication, "technical_score": profile.technical}
    row.update({column: int(skill in profile.skills) for skill, column in skill_columns.items()})
    features = ["department", "cgpa", "tenth_pct", "twelfth_pct", "backlogs", "internships", "projects", "certifications", "aptitude_score", "communication_score", "technical_score", "python", "java", "sql", "ml", "web_development", "cloud", "data_analytics"]
    return pd.DataFrame([row])[features]


def placement_model_row(profile: ProfileInput) -> pd.DataFrame:
    to_ten_point_scale = lambda value: max(1, min(10, int(round(value / 10))))
    return pd.DataFrame([{
        "Gender": profile.gender,
        "Degree": profile.degree,
        "Branch": profile.department,
        "CGPA": profile.cgpa,
        "Internships": profile.internships,
        "Projects": profile.projects,
        "Coding_Skills": to_ten_point_scale(profile.technical),
        "Communication_Skills": to_ten_point_scale(profile.communication),
        "Aptitude_Test_Score": profile.aptitude,
        "Soft_Skills_Rating": profile.soft_skills,
        "Backlogs": profile.backlogs,
    }], columns=MODEL_INPUT_COLUMNS)


@app.post("/api/predict")
def predict(payload: ProfileInput, user: UserDep, db: DbDep) -> dict[str, Any]:
    scores = assessment_scores(db, user.id)
    if any(score is None for score in scores.values()):
        raise HTTPException(status_code=422, detail="Complete both assessments before generating an estimate.")
    payload = payload.model_copy(update=scores)
    model_data = get_model_data()
    if payload.department not in model_data.Branch.unique():
        raise HTTPException(status_code=422, detail="Choose a branch from the list.")
    if payload.gender not in model_data.Gender.unique() or payload.degree not in model_data.Degree.unique():
        raise HTTPException(status_code=422, detail="Choose a gender and degree from the available options.")
    placement_model, salary_model = get_models()
    placement_row = placement_model_row(payload)
    salary_row = model_row(payload)
    probability = float(placement_model.predict_proba(placement_row)[0, 1])
    salary = max(0.0, float(salary_model.predict(salary_row)[0]))
    factors = placement_factors(placement_model, placement_row)
    actions = []
    if payload.cgpa < 7.5: actions.append("Strengthen core subjects with a regular study plan.")
    if payload.internships == 0: actions.append("Look for an internship, virtual experience, or industry project.")
    if payload.projects < 2: actions.append("Build and document two projects you can explain in an interview.")
    if payload.aptitude < 65: actions.append("Practise timed aptitude and logical reasoning questions.")
    if payload.communication < 65: actions.append("Practise concise answers using specific examples.")
    if payload.technical < 65: actions.append("Review fundamentals and practise coding or subject questions.")
    if not actions: actions.append("Keep practising and tailor your projects to the roles you want.")
    return {"provenance": model_provenance(), "factors": factors, "probability": round(probability * 100, 1), "salary_lpa": round(salary, 2), "readiness": "Strong" if probability >= .75 else "Developing" if probability >= .5 else "Needs focus", "actions": actions, "notice": "The placement score is based on the supplied dataset and is not validated for real placement or eligibility decisions. The package estimate remains from a separate synthetic demonstration model."}


def public_questions(kind: str, user: User, db: Session) -> tuple[list[dict[str, Any]], str]:
    if kind not in {"technical", "communication"}:
        raise HTTPException(status_code=404, detail="Assessment not found.")
    key = "TECH" if kind == "technical" else "COMM"
    previous = db.scalar(
        select(AssessmentAttempt)
        .where(AssessmentAttempt.user_id == user.id, AssessmentAttempt.kind == kind)
        .order_by(AssessmentAttempt.created_at.desc(), AssessmentAttempt.id.desc())
        .limit(1)
    )
    level = "foundation" if previous is None or previous.score / max(previous.total, 1) < 0.5 else (
        "developing" if previous.score / max(previous.total, 1) < 0.8 else "advanced"
    )
    questions = get_questions()[key]
    pools = {
        difficulty: [i for i, question in enumerate(questions) if question[5] == difficulty]
        for difficulty in ("foundation", "developing", "advanced")
    }
    mix = {
        "foundation": {"foundation": 10, "developing": 5},
        "developing": {"foundation": 5, "developing": 5, "advanced": 5},
        "advanced": {"developing": 5, "advanced": 10},
    }[level]
    chooser = random.Random(f"{user.id}:{kind}:{previous.id if previous else 0}")
    selected = [
        question_id
        for difficulty, count in mix.items()
        for question_id in chooser.sample(pools[difficulty], count)
    ]
    chooser.shuffle(selected)
    return [
        {"id": i, "topic": questions[i][0], "question": questions[i][1], "options": questions[i][2], "difficulty": questions[i][5]}
        for i in selected
    ], level


@app.get("/api/assessments/{kind}")
def assessment(kind: str, user: UserDep, db: DbDep) -> dict[str, Any]:
    questions, level = public_questions(kind, user, db)
    return {"kind": kind, "level": level, "questions": questions}


@app.post("/api/assessments/{kind}/submit")
def submit_assessment(kind: str, payload: AssessmentSubmission, user: UserDep, db: DbDep) -> dict[str, Any]:
    bank = get_questions().get("TECH" if kind == "technical" else "COMM" if kind == "communication" else "")
    if not bank:
        raise HTTPException(status_code=404, detail="Assessment not found.")
    question_ids = payload.question_ids or list(range(15))
    if (
        len(payload.answers) != 15
        or len(question_ids) != 15
        or len(set(question_ids)) != 15
        or any(index < 0 or index >= len(bank) for index in question_ids)
    ):
        raise HTTPException(status_code=422, detail="Submit 15 distinct questions with an answer for each.")
    questions = [bank[index] for index in question_ids]
    if any(answer < 0 or answer >= len(q[2]) for answer, q in zip(payload.answers, questions)):
        raise HTTPException(status_code=422, detail="Answer every question before submitting.")
    score = sum(answer == q[3] for answer, q in zip(payload.answers, questions))
    topic_results = {}
    for topic in dict.fromkeys(q[0] for q in questions):
        indices = [i for i, q in enumerate(questions) if q[0] == topic]
        topic_results[topic] = {"score": sum(payload.answers[i] == questions[i][3] for i in indices), "total": len(indices)}
    review = [{"id": question_ids[i], "topic": q[0], "question": q[1], "selected": payload.answers[i], "correct": q[3], "is_correct": payload.answers[i] == q[3], "explanation": q[4]} for i, q in enumerate(questions)]
    result = {"kind": kind, "score": score, "total": len(questions), "percent": round(score / len(questions) * 100, 1), "topic_scores": topic_results, "review": review}
    if payload.submission_id is not None:
        key = str(payload.submission_id)
        db.execute(text("SELECT pg_advisory_xact_lock(hashtextextended(:key, 0))"), {"key": f"{user.id}:{key}"})
        receipt = db.get(AssessmentReceipt, (user.id, key))
        if receipt:
            if receipt.result["kind"] != kind or [item["id"] for item in receipt.result["review"]] != question_ids or [item["selected"] for item in receipt.result["review"]] != payload.answers:
                raise HTTPException(409, "This submission ID was already used for different answers.")
            return receipt.result
    offered, level = public_questions(kind, user, db)
    difficulty = level if {item["id"] for item in offered} == set(question_ids) else "mixed"
    attempt = AssessmentAttempt(user_id=user.id, kind=kind, score=score, total=len(questions), topic_scores=topic_results, difficulty=difficulty)
    result["difficulty"] = difficulty
    db.add(attempt)
    db.flush()
    result["id"] = attempt.id
    if payload.submission_id is not None:
        db.add(AssessmentReceipt(user_id=user.id, submission_id=str(payload.submission_id), result=result))
    db.commit()
    return result


def serialize_action(action: PlanAction) -> dict[str, Any]:
    return {
        "id": action.id, "text": action.text, "completed": action.completed,
        "attempt_id": action.attempt_id, "topic": action.topic,
        "completed_at": action.completed_at.isoformat() if action.completed_at else None,
    }


@app.post("/api/plan/actions", status_code=201)
def add_action(payload: PlanActionInput, user: UserDep, db: DbDep) -> dict[str, Any]:
    if payload.attempt_id is not None or payload.topic is not None:
        attempt = db.get(AssessmentAttempt, payload.attempt_id) if payload.attempt_id else None
        if not attempt or attempt.user_id != user.id:
            raise HTTPException(status_code=404, detail="Assessment attempt not found.")
        if payload.topic not in attempt.topic_scores:
            raise HTTPException(status_code=422, detail="Choose a topic from this assessment.")
    action = PlanAction(user_id=user.id, text=payload.text.strip(), attempt_id=payload.attempt_id, topic=payload.topic)
    db.add(action)
    db.commit()
    db.refresh(action)
    return serialize_action(action)


@app.patch("/api/plan/actions/{action_id}")
def update_action(action_id: int, payload: PlanActionUpdate, user: UserDep, db: DbDep) -> dict[str, Any]:
    action = db.get(PlanAction, action_id)
    if not action or action.user_id != user.id:
        raise HTTPException(status_code=404, detail="Action not found.")
    if action.completed != payload.completed:
        action.completed_at = datetime.now(timezone.utc) if payload.completed else None
    action.completed = payload.completed
    db.commit()
    return serialize_action(action)


@app.get("/api/insights/skills")
def skill_insights(department: str | None = None) -> dict[str, Any]:
    df = get_data()
    if department:
        if department not in df.department.unique():
            raise HTTPException(status_code=422, detail="Choose a department from the list.")
        df = df[df.department == department]
    columns = {"python": "Python", "java": "Java", "sql": "SQL", "ml": "Machine Learning", "web_development": "Web Development", "cloud": "Cloud", "data_analytics": "Data Analytics"}
    return {"department": department or "All departments", "skills": [{"skill": label, "coverage": round(float(df[col].mean() * 100), 1)} for col, label in columns.items()], "synthetic": True}


@app.get("/api/insights/companies")
def company_insights() -> dict[str, Any]:
    placed = get_data().query("placed == 1")
    rows = placed.groupby("company").agg(hires=("student_id", "count"), average_package=("salary_lpa", "mean"), highest_package=("salary_lpa", "max")).sort_values("hires", ascending=False).round(2).reset_index()
    return {"companies": rows.to_dict(orient="records"), "synthetic": True}


@app.get("/api/insights/support")
def support_insights(threshold: int = Query(default=3, ge=1, le=7)) -> dict[str, Any]:
    df = get_data().copy()
    flags = ((df.cgpa < 7).astype(int) + (df.technical_score < 60).astype(int) + (df.aptitude_score < 60).astype(int) + (df.communication_score < 60).astype(int) + (df.internships == 0).astype(int) + (df.projects < 2).astype(int) + (df.backlogs > 0).astype(int))
    count = int((flags >= threshold).sum())
    return {"threshold": threshold, "records": count, "share": round(count / len(df) * 100, 1), "notice": "Aggregate indicators from synthetic records only. Not a validated risk score or judgement about students."}


@app.get("/api/model-metrics")
def model_metrics() -> dict[str, Any]:
    return get_metrics()
