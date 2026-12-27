from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StrictStr

app = FastAPI()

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

def find_task(task_id):
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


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

@app.post("/tasks", status_code=201)
def create_task(body: NewTask):
    global next_id
    title = body.title.strip()
    if not title:
        return error(400, "Title must not be empty")
    task = {"id": next_id, "title": title, "done": False}
    tasks.append(task)
    next_id += 1
    return task


@app.get("/tasks")
def list_tasks():
    return tasks


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    task = find_task(task_id)
    if task is None:
        return error(404, f"Task {task_id} not found")
    return task