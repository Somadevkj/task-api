# Task API with Auth

A FastAPI to-do API with PostgreSQL in Docker, and sign up, log in and log out using Supabase Auth.

## Setup

1. Create a free Supabase project and turn off **Confirm email** (Authentication, Sign In / Providers, Email).
2. Copy `.env.example` to `.env`.
3. Set `SUPABASE_URL` and `SUPABASE_KEY` (the publishable key, never the secret key). `POSTGRES_PASSWORD` is the local database password.

## Run

Needs Docker Desktop:

```
docker compose up --build
```

Then open http://localhost:8000/docs.

## Authentication (Supabase)

Before running, create a Supabase project, turn off **Confirm email**, and set `SUPABASE_URL` and `SUPABASE_KEY` (publishable key only) in `.env`. Then run `docker compose up --build`.

| Method | Path | Token needed | Success |
|---|---|---|---|
| POST | `/auth/signup` | No | 201 |
| POST | `/auth/login` | No | 200 |
| POST | `/auth/logout` | Yes | 204 |
| GET | `/protected/profile` | Yes | 200 |
| GET | `/public/info` | No | 200 |

`/protected/dashboard` also needs a token. Send it as `Authorization: Bearer <token>`. Missing input gives 400; a bad or missing token, or a wrong password, gives 401. Task endpoints are not protected.

## Swagger UI

![Swagger UI](swagger.png)