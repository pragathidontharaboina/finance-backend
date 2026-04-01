# Finance Data Processing and Access Control System

A simple backend project built with FastAPI + SQLAlchemy + SQLite.

## Features

- User and role management (admin, analyst, viewer)
- Role-based access control for endpoints
- CRUD for financial records with filters and pagination
- Dashboard summary: total income/expenses/net, category totals, recent transactions
- Simple token-based auth (mock)
- Clean project structure

## Project structure

- `app/main.py` - app startup, router includes, auth token endpoint
- `app/models.py` - SQLAlchemy ORM models
- `app/schemas.py` - Pydantic request/response models
- `app/database.py` - SQLite setup
- `app/auth.py` - mock auth and RBAC dependencies
- `app/routers/` - API route modules for users/records/dashboard

## Installation

1. Create venv: `python -m venv .venv`
2. Activate: `source .venv/Scripts/activate` (Windows) or `source .venv/bin/activate` (macOS/linux)
3. Install packages: `pip install -r requirements.txt`
4. Run server:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Authentication

The server seeds 3 users on startup:

- admin (role admin) token: `admin-token`
- analyst (role analyst) token: `analyst-token`
- viewer (role viewer) token: `viewer-token`

Use `Authorization: Bearer <token>`.

## API endpoints

### Auth
- `POST /auth/token?username=admin` returns token

### Users (admin only)
- `POST /users/`
- `GET /users/`
- `GET /users/{id}`
- `PUT /users/{id}`
- `DELETE /users/{id}`

### Records
- `POST /records/` (admin)
- `GET /records/?type=income&category=Food&start_date=2026-01-01&end_date=2026-12-31&skip=0&limit=50`
- `GET /records/{id}`
- `PUT /records/{id}` (admin)
- `DELETE /records/{id}` (admin)

### Dashboard
- `GET /dashboard/summary`

## Example Postman request

1. Get token:
- METHOD: POST
- URL: `http://localhost:8000/auth/token?username=admin`

2. Create record (admin):
- METHOD: POST
- URL: `http://localhost:8000/records/`
- Headers: `Authorization: Bearer admin-token`, `Content-Type: application/json`
- Body:
```json
{
  "amount": 1350.5,
  "type": "income",
  "category": "Sales",
  "date": "2026-04-01",
  "note": "April subscription"
}
```

3. Get records (viewer):
- METHOD: GET
- URL: `http://localhost:8000/records/`
- Headers: `Authorization: Bearer viewer-token`

4. Dashboard summary:
- METHOD: GET
- URL: `http://localhost:8000/dashboard/summary`
- Headers: `Authorization: Bearer analyst-token`
