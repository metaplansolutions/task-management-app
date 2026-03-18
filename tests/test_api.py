"""Integration tests for the FastAPI application."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from fastapi.testclient import TestClient
from app import create_app


def test_list_tasks():
    app = create_app(testing=True)
    client = TestClient(app)
    client.post("/api/login", json={"username": "demo", "password": "demo123"})
    resp = client.get("/api/tasks")
    assert resp.status_code == 200


def test_create_task():
    app = create_app(testing=True)
    client = TestClient(app)
    client.post("/api/login", json={"username": "demo", "password": "demo123"})
    resp = client.post("/api/tasks", json={"title": "New Task", "category": "work", "priority": "medium"})
    assert resp.status_code == 201
    assert resp.json()["title"] == "New Task"


def test_login_invalid_credentials():
    app = create_app(testing=True)
    client = TestClient(app)
    resp = client.post("/api/login", json={"username": "demo", "password": "wrongpass"})
    assert resp.status_code == 401


def test_tasks_require_auth():
    app = create_app(testing=True)
    client = TestClient(app, raise_server_exceptions=False)
    resp = client.get("/api/tasks")
    assert resp.status_code == 401


def test_update_task():
    app = create_app(testing=True)
    client = TestClient(app)
    client.post("/api/login", json={"username": "demo", "password": "demo123"})
    create_resp = client.post("/api/tasks", json={"title": "Update Me", "category": "test", "priority": "low"})
    task_id = create_resp.json()["id"]
    update_resp = client.put(f"/api/tasks/{task_id}", json={"status": "done"})
    assert update_resp.status_code == 200
    assert update_resp.json()["status"] == "done"


def test_delete_task():
    app = create_app(testing=True)
    client = TestClient(app)
    client.post("/api/login", json={"username": "demo", "password": "demo123"})
    create_resp = client.post("/api/tasks", json={"title": "Delete Me", "category": "test", "priority": "low"})
    task_id = create_resp.json()["id"]
    del_resp = client.delete(f"/api/tasks/{task_id}")
    assert del_resp.status_code == 204


def test_filter_tasks_by_status():
    app = create_app(testing=True)
    client = TestClient(app)
    client.post("/api/login", json={"username": "demo", "password": "demo123"})
    client.post("/api/tasks", json={"title": "Todo Task", "status": "todo", "priority": "low"})
    client.post("/api/tasks", json={"title": "Done Task", "status": "done", "priority": "low"})
    resp = client.get("/api/tasks?status=done")
    assert resp.status_code == 200
    tasks = resp.json()
    assert all(t["status"] == "done" for t in tasks)


def test_export_csv():
    app = create_app(testing=True)
    client = TestClient(app)
    client.post("/api/login", json={"username": "demo", "password": "demo123"})
    resp = client.get("/api/tasks/export")
    assert resp.status_code == 200
    assert "text/csv" in resp.headers["content-type"]
    assert "id,title" in resp.text


def test_logout():
    app = create_app(testing=True)
    client = TestClient(app)
    client.post("/api/login", json={"username": "demo", "password": "demo123"})
    resp = client.post("/api/logout")
    assert resp.status_code == 200
