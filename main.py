from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI()

# The "database": a list in memory. It resets when the server restarts.
tasks = [
    {"id": 1, "title": "Read the assignment", "done": True},
    {"id": 2, "title": "Build the API", "done": False},
    {"id": 3, "title": "Publish to GitHub", "done": False},
]


def find_task(task_id):
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


def error(status, message):
    return JSONResponse(status_code=status, content={"error": message})

@app.get("/tasks")
def list_tasks():
    return tasks


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    task = find_task(task_id)
    if task is None:
        return error(404, f"Task {task_id} not found")
    return task