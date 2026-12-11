# Database-Backed Calculator API

A FastAPI calculator service that evaluates arithmetic expressions, supports calculator-style percentages, and persists successful calculations in MySQL. Calculations made within a 10-second interval are grouped into a database session.

## Technology

- Python 3.12
- FastAPI
- SQLModel / SQLAlchemy
- MySQL 8.4
- Docker Compose
- pytest

## API

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/` | Service status response. |
| `GET` | `/test-db` | Checks that the application can query the database. |
| `POST` | `/calculate` | Evaluates and stores a calculation. |
| `GET` | `/history?limit=50` | Lists stored successful calculations. |
| `DELETE` | `/history` | Removes all calculation history and sessions. |

Example request:

```json
POST /calculate
{
  "expr": "5 + 10%"
}
```

Example response:

```json
{
  "ok": true,
  "expr": "5 + 10%",
  "result": 5.5,
  "error": ""
}
```

## Run with Docker Compose

1. Create a local environment file from the committed template:

   ```bash
   cp .env.example .env
   ```

2. Replace the example passwords in `.env` with local secrets. Do not commit this file.

3. Start the API and MySQL:

   ```bash
   docker compose up --build
   ```

The API is available at `http://localhost:34242`, and interactive documentation is available at `/docs`.

Validate Compose configuration before starting containers:

```bash
docker compose config --quiet
```

## Run tests

Install the locked development dependencies with uv:

```bash
uv sync --locked
uv run pytest -q
```

If another virtual environment is active in your shell, run the project interpreter explicitly:

```bash
.venv/bin/python -m pytest -q
```

The tests use an in-memory SQLite database and do not require MySQL or Docker.

## Credential and artifact policy

`.env` is intentionally ignored. Use `.env.example` as the configuration template. Virtual environments, Python caches, pytest caches, and macOS `.DS_Store` metadata are also excluded from version control.
