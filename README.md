# Task Management App

A full-stack task manager built with **FastAPI**, **SQLAlchemy**, and a **vanilla JS SPA** frontend. Features user authentication, task CRUD, filtering, and CSV export — all wrapped in an accessible dark-theme UI.

---

## Features

- Session-based authentication (signed cookies via `itsdangerous`)
- Create, edit, delete tasks with title, description, category, priority, status, and due date
- Filter tasks by status, priority, and category
- Export all tasks to CSV
- Accessible dark theme — blue for high priority, orange for medium, gray for low (no red/green)
- Interactive API docs at `/docs`

---

## Tech Stack

| Layer    | Technology                        |
|----------|-----------------------------------|
| Backend  | FastAPI, SQLAlchemy 2.x, Pydantic |
| Auth     | itsdangerous (URLSafeTimedSerializer) |
| Frontend | Vanilla JS, Jinja2 templates      |
| Database | SQLite (default) / any SQLAlchemy-supported DB |

---

## Installation

```bash
# 1. Clone or copy the project
cd demo-projects/task-management-app

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Usage

### Seed demo data

```bash
python seed_data.py
# Creates demo user (username=demo, password=demo123) and 8 sample tasks
```

### Start the server

```bash
uvicorn app:create_app --factory --reload --host 0.0.0.0 --port 8000
```

Then open [http://localhost:8000](http://localhost:8000) in your browser.

Log in with **demo / demo123**.

---

## API Reference

Interactive docs are available at **[http://localhost:8000/docs](http://localhost:8000/docs)** when the server is running.

| Method | Endpoint              | Auth | Description                             |
|--------|-----------------------|------|-----------------------------------------|
| POST   | `/api/login`          | No   | Authenticate and set session cookie     |
| POST   | `/api/logout`         | Yes  | Clear session cookie                    |
| GET    | `/api/tasks`          | Yes  | List tasks (filter: status/priority/category) |
| POST   | `/api/tasks`          | Yes  | Create a new task (returns 201)         |
| PUT    | `/api/tasks/{id}`     | Yes  | Update an existing task                 |
| DELETE | `/api/tasks/{id}`     | Yes  | Delete a task (returns 204)             |
| GET    | `/api/tasks/export`   | Yes  | Download all tasks as CSV               |

### Example: Create a task

```bash
curl -s -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{"title": "My Task", "category": "work", "priority": "high"}'
```

---

## Running Tests

```bash
pip install pytest httpx
pytest tests/ -v
```

---

## Project Structure

```
task-management-app/
├── app.py          # FastAPI factory (create_app)
├── models.py       # SQLAlchemy User + Task models
├── db.py           # DB init and session factory
├── auth.py         # Session-based auth helpers
├── seed_data.py    # Demo user + 8 sample tasks
├── requirements.txt
├── templates/
│   └── index.html  # SPA shell
├── static/
│   ├── css/style.css
│   └── js/app.js
└── tests/
    ├── test_models.py
    └── test_api.py
```
