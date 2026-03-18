"""Seed the database with a demo user and sample tasks.

Usage:
    python seed_data.py [--db-url sqlite:///./tasks.db]
"""

import argparse
import sys
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from db import get_session, init_db
from models import Task, User


SAMPLE_TASKS = [
    {
        "title": "Design database schema",
        "description": "Finalise entity-relationship diagram and column types.",
        "category": "engineering",
        "priority": "high",
        "status": "done",
        "due_date": (datetime.utcnow() - timedelta(days=5)).strftime("%Y-%m-%d"),
    },
    {
        "title": "Set up CI/CD pipeline",
        "description": "Configure GitHub Actions for lint, test, and deploy stages.",
        "category": "devops",
        "priority": "high",
        "status": "in_progress",
        "due_date": (datetime.utcnow() + timedelta(days=2)).strftime("%Y-%m-%d"),
    },
    {
        "title": "Write API documentation",
        "description": "Document all endpoints with request/response examples.",
        "category": "docs",
        "priority": "medium",
        "status": "todo",
        "due_date": (datetime.utcnow() + timedelta(days=7)).strftime("%Y-%m-%d"),
    },
    {
        "title": "Implement user authentication",
        "description": "Session-based auth with signed cookies via itsdangerous.",
        "category": "engineering",
        "priority": "high",
        "status": "done",
        "due_date": None,
    },
    {
        "title": "Add CSV export feature",
        "description": "Allow users to download all tasks as a CSV file.",
        "category": "engineering",
        "priority": "medium",
        "status": "done",
        "due_date": None,
    },
    {
        "title": "Write unit tests",
        "description": "Achieve at least 80% coverage for models and API routes.",
        "category": "testing",
        "priority": "high",
        "status": "in_progress",
        "due_date": (datetime.utcnow() + timedelta(days=3)).strftime("%Y-%m-%d"),
    },
    {
        "title": "Performance audit",
        "description": "Profile slow queries and add necessary indexes.",
        "category": "engineering",
        "priority": "low",
        "status": "todo",
        "due_date": (datetime.utcnow() + timedelta(days=14)).strftime("%Y-%m-%d"),
    },
    {
        "title": "Onboarding walkthrough",
        "description": "Create a short interactive guide for new users.",
        "category": "ux",
        "priority": "medium",
        "status": "todo",
        "due_date": (datetime.utcnow() + timedelta(days=10)).strftime("%Y-%m-%d"),
    },
]


def seed(db_url: str = "sqlite:///./tasks.db") -> None:
    engine = init_db(db_url)
    SessionLocal = get_session(engine)

    with Session(engine) as session:
        # Create or retrieve demo user
        user = session.query(User).filter_by(username="demo").first()
        if user is None:
            user = User(username="demo")
            user.set_password("demo123")
            session.add(user)
            session.flush()
            print("Created demo user  (username=demo, password=demo123)")
        else:
            print("Demo user already exists — skipping user creation.")

        # Seed tasks only if none exist for this user
        existing = session.query(Task).filter_by(user_id=user.id).count()
        if existing > 0:
            print(f"{existing} tasks already present for demo user — skipping task seed.")
        else:
            now = datetime.utcnow()
            for t in SAMPLE_TASKS:
                session.add(
                    Task(
                        title=t["title"],
                        description=t["description"],
                        category=t["category"],
                        priority=t["priority"],
                        status=t["status"],
                        due_date=t["due_date"],
                        user_id=user.id,
                        created_at=now,
                        updated_at=now,
                    )
                )
            print(f"Seeded {len(SAMPLE_TASKS)} sample tasks.")

        session.commit()

    print("Seed complete.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed the Task Management App database.")
    parser.add_argument(
        "--db-url",
        default="sqlite:///./tasks.db",
        help="SQLAlchemy database URL (default: sqlite:///./tasks.db)",
    )
    args = parser.parse_args()
    seed(args.db_url)
