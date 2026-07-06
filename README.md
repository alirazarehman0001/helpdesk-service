# Helpdesk Service (Standalone)

Fully isolated ticket support service. Own DB, own auth, own repo — no dependency on the main product.

## Stack
FastAPI + SQLAlchemy (async) + PostgreSQL + Alembic + JWT auth.

## Setup

```bash
cp .env.example .env   # edit SECRET_KEY
docker compose up -d --build
```

API runs at `http://localhost:8001`. Postgres runs at `localhost:5433`.

## First-time DB migration

```bash
docker compose exec helpdesk-api alembic revision --autogenerate -m "init"
docker compose exec helpdesk-api alembic upgrade head
```

## Create the first super admin

```bash
docker compose exec helpdesk-api python -m app.seeder
```

## Auth flow

- `POST /auth/register` — customer self-registers (email, name, password)
- `POST /auth/login` — form-encoded (`username` = email, `password`), returns JWT pair
- Pass `Authorization: Bearer <access_token>` on all `/tickets` routes

## Ticket endpoints

| Method | Endpoint | Who |
|---|---|---|
| POST | `/tickets/` | Customer |
| GET | `/tickets/` | Customer (own tickets) |
| GET | `/tickets/{id}` | Owner or super admin |
| POST | `/tickets/{id}/replies` | Owner or super admin |
| GET | `/tickets/admin/all?status=` | Super admin |
| PATCH | `/tickets/admin/{id}/status` | Super admin (status and/or assign) |

## Notes / next steps
- No email notifications yet — hook into a `templates/emails` folder later if needed.
- `role` field only supports `customer` / `super_admin` — extend `UserRole` enum if you need agent-level roles later.
- CORS is not configured — add `CORSMiddleware` in `app/main.py` once you know which frontend origin will call this.
