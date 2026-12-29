# Task API

A small CRUD API for a to-do list, built with Python and FastAPI. Tasks are stored in SQLite, so they survive a server restart.

## Why SQLite

It is a single file, needs no server or setup, and keeps data after a restart. The file is `tasks.db`, created automatically with three example tasks. It is git-ignored, so each clone starts fresh.

## Install and run

Needs Python 3.10 or newer. From the project folder:

```bash
pip install -r requirements.txt && python -m uvicorn main:app --port 8000
```

Open http://localhost:8000/docs for Swagger UI.

## Endpoints

|Method|Path|What it does|Status codes|
|-|-|-|-|
|GET|`/`|Describe the API|200|
|GET|`/health`|Health check|200|
|GET|`/tasks`|List all tasks|200|
|GET|`/tasks/{id}`|Get one task|200, 400, 404|
|POST|`/tasks`|Create a task from `{"title": "..."}`|201, 400|
|PUT|`/tasks/{id}`|Update `title` and/or `done`|200, 400, 404|
|DELETE|`/tasks/{id}`|Delete a task|204, 400, 404|

A 400 on a `{id}` route means the id was not a number, or (for PUT) the body was invalid. Errors look like `{"error": "Task 99 not found"}`.

## Example

```
$ curl -i -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d '{"title":"Buy milk"}'
HTTP/1.1 201 Created
date: Sun, 27 Dec 2026 07:21:49 GMT
server: uvicorn
content-length: 40
content-type: application/json

{"id":4,"title":"Buy milk","done":false}
```

## Swagger UI

![Swagger UI](swagger.png)



## Exploring the database

```sql
DELETE FROM tasks WHERE done = 1;
```

This query deleted every completed task. Because I had just marked all tasks as done, it removed all three, and GET /tasks returned an empty list [] without restarting the server.

## Database (Docker)

```
docker run --name taskdb -e POSTGRES_PASSWORD=dev -e POSTGRES_DB=tasks -p 5433:5432 -v taskdata:/var/lib/postgresql/data -d postgres:17
```