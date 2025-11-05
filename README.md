# Boilerplate FastAPI

FastAPI starter template wired for PostgreSQL, async SQLModel ORM, Docker, and basic CRUD examples.

## Features

- FastAPI app structure with modular routers and settings management
- Async SQLModel setup targeting PostgreSQL (with `asyncpg` driver)
- Automatic schema creation on startup
- Dockerfile and docker-compose for local development (API + Postgres)
- `.env` driven configuration via `pydantic-settings`
- Sample `Item` model with CRUD endpoints (`/api/items`)
- JWT authentication with user, role, permission, and menu management APIs
- Pytest + HTTPX async integration tests using in-memory SQLite

## Getting Started

### 1. Environment

Duplicate `.env.example` to `.env` and adjust values if needed.

```bash
cp .env.example .env
```

### 2. Local Development (Docker)

```bash
docker compose up --build
```

API available at `http://localhost:8000`, interactive docs at `/docs`.

### 3. Local Development (host Python)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Update `DATABASE_URL` in `.env` to point at your PostgreSQL instance.

### 4. Authentication quickstart

1. Create a user:
	 ```bash
	 curl -X POST http://localhost:8000/api/users \
		 -H "Content-Type: application/json" \
		 -d '{"email":"admin@example.com","password":"StrongPass123","role_ids":[]}'
	 ```
2. Exchange credentials for a token:
	 ```bash
	 curl -X POST http://localhost:8000/api/auth/login \
		 -H "Content-Type: application/x-www-form-urlencoded" \
		 -d "username=admin@example.com&password=StrongPass123"
	 ```
3. Call protected endpoints with `Authorization: Bearer <token>`.

### 5. Running Tests

```bash
pip install -e .[dev]
pytest
```

The test suite uses an in-memory SQLite database to validate the sample CRUD endpoints.
