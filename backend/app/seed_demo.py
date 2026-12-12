"""Create the presentation account on the local demo database."""

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from backend.app.main import (
    LOCAL_AUTH,
    AssessmentAttempt,
    PlanAction,
    SessionLocal,
    User,
    engine,
    get_questions,
    password_hash,
)


def seed_demo() -> None:
    if not LOCAL_AUTH or engine.url.host not in {"localhost", "127.0.0.1", "db"}:
        return

    with SessionLocal.begin() as db:
        account = insert(User).values(
            email="demo-student@example.com",
            name="Demo Student",
            password_hash=password_hash.hash("PlacifyDemo2026!"),
        )
        account = account.on_conflict_do_update(
            index_elements=[User.email],
            set_={"password_hash": account.excluded.password_hash},
        )
        user_id = db.scalar(account.returning(User.id))
        completed = set(db.scalars(
            select(AssessmentAttempt.kind).where(AssessmentAttempt.user_id == user_id)
        ))

        for kind, bank in (("technical", "TECH"), ("communication", "COMM")):
            if kind in completed:
                continue
            questions = get_questions()[bank]
            topics = {}
            for index, question in enumerate(questions):
                topic = topics.setdefault(question[0], {"score": 0, "total": 0})
                topic["total"] += 1
                topic["score"] += int(index % 4 != 0)
            db.add(AssessmentAttempt(
                user_id=user_id,
                kind=kind,
                score=sum(topic["score"] for topic in topics.values()),
                total=len(questions),
                topic_scores=topics,
            ))
        if db.scalar(select(PlanAction.id).where(PlanAction.user_id == user_id).limit(1)) is None:
            db.add_all([
                PlanAction(user_id=user_id, text="Describe one project using a specific example", completed=True),
                PlanAction(user_id=user_id, text="Practise five SQL joins and explain the results", completed=False),
            ])


if __name__ == "__main__":
    seed_demo()
