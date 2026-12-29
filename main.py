from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.openapi.utils import get_openapi
from pydantic import BaseModel, StrictBool, StrictStr
import sqlite3

app = FastAPI(title="Task API", version="1.0")
DB_FILE = "tasks.db"


def get_db():
    db = sqlite3.connect(DB_FILE)
    db.row_factory = sqlite3.Row  # lets us read columns by name
    return db


def init_db():
    db = get_db()
    with db:  # saves the changes, or undoes them if something fails
        db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0
            )
        """)
        count = db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        if count == 0:
            db.executemany(
                "INSERT INTO tasks (title, done) VALUES (?, ?)",
                [
                    ("Read the assignment", 1),
                    ("Build the API", 0),
                    ("Publish to GitHub", 0),
                ],
            )
    db.close()


init_db()

def row_to_task(row):
    return {"id": row["id"], "title": row["title"], "done": bool(row["done"])}


def fetch_task(task_id):
    db = get_db()
    row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    db.close()
    return row_to_task(row) if row else None

# The "database": a list in memory. It resets when the server restarts.
tasks = [
    {"id": 1, "title": "Read the assignment", "done": True},
    {"id": 2, "title": "Build the API", "done": False},
    {"id": 3, "title": "Publish to GitHub", "done": False},
]


# The next free id. It only goes up, so a deleted id is never reused.
next_id = 4


class NewTask(BaseModel):
    title: StrictStr

    model_config = {"json_schema_extra": {"examples": [{"title": "Buy milk"}]}}


class TaskUpdate(BaseModel):
    title: StrictStr | None = None
    done: StrictBool | None = None

    model_config = {
        "json_schema_extra": {"examples": [{"title": "Buy oat milk", "done": True}]}
    }


def find_task(task_id):
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


NOT_FOUND = {404: {"description": "Task not found"}}
BAD_REQUEST = {400: {"description": "Invalid input"}}


def error(status, message):
    return JSONResponse(status_code=status, content={"error": message})


# FastAPI answers bad input with 422 by default. The assignment asks for 400.
@app.exception_handler(RequestValidationError)
def invalid_request(request: Request, exc: RequestValidationError):
    first = exc.errors()[0]
    if first["type"] == "json_invalid":
        return error(400, "Body must be valid JSON")
    field = ".".join(str(part) for part in first["loc"][1:]) or "body"
    return error(400, f"Invalid {field}: {first['msg']}")


@app.get("/", summary="Describe the API")
def root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}


@app.get("/health", summary="Check the server is alive")
def health():
    return {"status": "ok"}


@app.get("/tasks", summary="List all tasks")
def list_tasks():
        db = get_db()
        rows = db.execute("SELECT * FROM tasks ORDER BY id").fetchall()
        db.close()
        return [row_to_task(row) for row in rows]



@app.get("/tasks/{task_id}", summary="Get one task", responses={**NOT_FOUND, **BAD_REQUEST})
def get_task(task_id: int):
    task = fetch_task(task_id)
    if task is None:
        return error(404, f"Task {task_id} not found")
    return task

@app.post("/tasks", status_code=201, summary="Create a task", responses=BAD_REQUEST)
def create_task(body: NewTask):
    title = body.title.strip()
    if not title:
        return error(400, "Title must not be empty")
    db = get_db()
    with db:
        cursor = db.execute(
            "INSERT INTO tasks (title, done) VALUES (?, ?)", (title, 0)
        )
    db.close()
    return fetch_task(cursor.lastrowid)

@app.put("/tasks/{task_id}", summary="Update a task", responses={**NOT_FOUND, **BAD_REQUEST})
def update_task(task_id: int, body: TaskUpdate):
    task = fetch_task(task_id)
    if task is None:
        return error(404, f"Task {task_id} not found")
    if body.title is None and body.done is None:
        return error(400, "Send a title and/or done")
    if body.title is not None and not body.title.strip():
        return error(400, "Title must not be empty")
    title = body.title.strip() if body.title is not None else task["title"]
    done = body.done if body.done is not None else task["done"]
    db = get_db()
    with db:
        db.execute(
            "UPDATE tasks SET title = ?, done = ? WHERE id = ?",
            (title, int(done), task_id),
        )
    db.close()
    return fetch_task(task_id)


@app.delete("/tasks/{task_id}", status_code=204, summary="Delete a task", responses={**NOT_FOUND, **BAD_REQUEST})
def delete_task(task_id: int):
    db = get_db()
    with db:
        cursor = db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.close()
    if cursor.rowcount == 0:
        return error(404, f"Task {task_id} not found")
    return Response(status_code=204)


# Remove the automatic 422 from the docs, because this API returns 400 instead.
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(title=app.title, version=app.version, routes=app.routes)
    for path in schema["paths"].values():
        for operation in path.values():
            operation["responses"].pop("422", None)
    for name in ("HTTPValidationError", "ValidationError"):
        schema["components"]["schemas"].pop(name, None)
    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi
