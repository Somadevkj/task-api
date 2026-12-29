# Task API

A CRUD API for a to-do list, built with Python, FastAPI and PostgreSQL, running in Docker.

## Run it

Needs Docker Desktop. Copy the example settings, then start everything:

```
cp .env.example .env
docker compose up
```

In Windows Command Prompt, use `copy` instead of `cp`. Open http://localhost:8000/docs for Swagger UI.

## Settings

See `.env.example`. `POSTGRES_PASSWORD` is used by Docker Compose. `DATABASE_URL` is only needed to run the app outside Docker. `.env` is git-ignored.

## Endpoints

| Method | Path | What it does | Status codes |
|---|---|---|---|
| GET | `/` | Describe the API | 200 |
| GET | `/health` | Health check | 200 |
| GET | `/tasks` | List all tasks | 200 |
| GET | `/tasks/{id}` | Get one task | 200, 400, 404 |
| POST | `/tasks` | Create a task | 201, 400 |
| PUT | `/tasks/{id}` | Update title and/or done | 200, 400, 404 |
| DELETE | `/tasks/{id}` | Delete a task | 204, 400, 404 |

## Example

```
$ curl -i -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d '{"title":"Compose test"}'
HTTP/1.1 201 Created
date: Tue, 29 Dec 2026 12:03:59 GMT
server: uvicorn
content-length: 44
content-type: application/json

{"id":4,"title":"Compose test","done":false}
```

## Data in Postgres

![Tasks table in psql](db-postgres.png)

## Swagger UI

![Swagger UI](swagger.png)