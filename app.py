"""FastAPI application factory for the Task Management App."""

import csv
import io
from datetime import datetime
from typing import Any

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from sqlalchemy.orm import Session

import auth
from db import get_session, init_db
from models import Task, User

# ---------------------------------------------------------------------------
# Pydantic schemas
# ---------------------------------------------------------------------------


class LoginRequest(BaseModel):
    username: str
    password: str


class TaskCreate(BaseModel):
    title: str
    description: str | None = None
    category: str = "general"
    priority: str = "medium"
    status: str = "todo"
    due_date: str | None = None


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    category: str | None = None
    priority: str | None = None
    status: str | None = None
    due_date: str | None = None


# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------


def _task_to_dict(task: Task) -> dict[str, Any]:
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "category": task.category,
        "priority": task.priority,
        "status": task.status,
        "due_date": task.due_date,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "updated_at": task.updated_at.isoformat() if task.updated_at else None,
        "user_id": task.user_id,
    }


def create_app(testing: bool = False) -> FastAPI:
    """Create and configure the FastAPI application.

    Parameters
    ----------
    testing:
        When True, uses an in-memory SQLite database and seeds a demo user
        with username 'demo' and password 'demo123'.
    """
    app = FastAPI(
        title="Task Management App",
        description="A simple task manager with user authentication.",
        version="1.0.0",
    )

    # --- Database setup ---
    db_url = "sqlite://" if testing else "sqlite:///./tasks.db"
    # connect_args needed for SQLite in-memory with multiple threads
    if testing:
        from sqlalchemy import create_engine
        from sqlalchemy.pool import StaticPool
        from models import Base

        engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(engine)
    else:
        engine = init_db(db_url)

    SessionLocal = get_session(engine)

    # --- Seed demo user in testing mode ---
    if testing:
        with Session(engine) as session:
            if not session.query(User).filter_by(username="demo").first():
                demo_user = User(username="demo")
                demo_user.set_password("demo123")
                session.add(demo_user)
                session.commit()
                user_id = demo_user.id
            else:
                user_id = session.query(User).filter_by(username="demo").first().id

            sample_tasks = [
                Task(
                    title="Set up CI pipeline",
                    category="engineering",
                    priority="high",
                    status="in_progress",
                    user_id=user_id,
                ),
                Task(
                    title="Write unit tests",
                    category="engineering",
                    priority="high",
                    status="todo",
                    user_id=user_id,
                ),
                Task(
                    title="Update documentation",
                    category="docs",
                    priority="medium",
                    status="todo",
                    user_id=user_id,
                ),
            ]
            session.add_all(sample_tasks)
            session.commit()

    # --- Static files + templates ---
    import os

    base_dir = os.path.dirname(__file__)

    templates = Jinja2Templates(directory=os.path.join(base_dir, "templates"))

    if not testing:
        app.mount(
            "/static",
            StaticFiles(directory=os.path.join(base_dir, "static")),
            name="static",
        )

    # -----------------------------------------------------------------------
    # Routes
    # -----------------------------------------------------------------------

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    async def index(request: Request):
        return templates.TemplateResponse("index.html", {"request": request})

    @app.post("/api/login")
    async def login(body: LoginRequest, response: Response):
        with Session(engine) as session:
            user = session.query(User).filter_by(username=body.username).first()
            if not user or not user.check_password(body.password):
                raise HTTPException(status_code=401, detail="Invalid credentials")
            auth.create_session(response, user.id)
            return {"message": "Logged in", "username": user.username}

    @app.post("/api/logout")
    async def logout(response: Response):
        response.delete_cookie(auth.COOKIE_NAME)
        return {"message": "Logged out"}

    @app.get("/api/tasks")
    async def list_tasks(
        request: Request,
        status: str | None = None,
        priority: str | None = None,
        category: str | None = None,
    ):
        user_id = auth.require_auth(request)
        with Session(engine) as session:
            query = session.query(Task).filter(Task.user_id == user_id)
            if status:
                query = query.filter(Task.status == status)
            if priority:
                query = query.filter(Task.priority == priority)
            if category:
                query = query.filter(Task.category == category)
            tasks = query.order_by(Task.created_at.desc()).all()
            return [_task_to_dict(t) for t in tasks]

    @app.post("/api/tasks", status_code=201)
    async def create_task(body: TaskCreate, request: Request):
        user_id = auth.require_auth(request)
        with Session(engine) as session:
            task = Task(
                title=body.title,
                description=body.description,
                category=body.category,
                priority=body.priority,
                status=body.status,
                due_date=body.due_date,
                user_id=user_id,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            session.add(task)
            session.commit()
            return _task_to_dict(task)

    @app.put("/api/tasks/{task_id}")
    async def update_task(task_id: int, body: TaskUpdate, request: Request):
        user_id = auth.require_auth(request)
        with Session(engine) as session:
            task = (
                session.query(Task)
                .filter(Task.id == task_id, Task.user_id == user_id)
                .first()
            )
            if not task:
                raise HTTPException(status_code=404, detail="Task not found")
            for field, value in body.model_dump(exclude_none=True).items():
                setattr(task, field, value)
            task.updated_at = datetime.utcnow()
            session.commit()
            return _task_to_dict(task)

    @app.delete("/api/tasks/{task_id}", status_code=204)
    async def delete_task(task_id: int, request: Request):
        user_id = auth.require_auth(request)
        with Session(engine) as session:
            task = (
                session.query(Task)
                .filter(Task.id == task_id, Task.user_id == user_id)
                .first()
            )
            if not task:
                raise HTTPException(status_code=404, detail="Task not found")
            session.delete(task)
            session.commit()

    @app.get("/api/tasks/export")
    async def export_tasks(request: Request):
        user_id = auth.require_auth(request)
        with Session(engine) as session:
            tasks = (
                session.query(Task)
                .filter(Task.user_id == user_id)
                .order_by(Task.created_at.desc())
                .all()
            )
        output = io.StringIO()
        writer = csv.DictWriter(
            output,
            fieldnames=["id", "title", "description", "category", "priority", "status", "due_date", "created_at", "updated_at"],
        )
        writer.writeheader()
        for task in tasks:
            writer.writerow({
                "id": task.id,
                "title": task.title,
                "description": task.description or "",
                "category": task.category,
                "priority": task.priority,
                "status": task.status,
                "due_date": task.due_date or "",
                "created_at": task.created_at.isoformat() if task.created_at else "",
                "updated_at": task.updated_at.isoformat() if task.updated_at else "",
            })
        output.seek(0)
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=tasks.csv"},
        )

    return app


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(create_app(), host="0.0.0.0", port=8000)
