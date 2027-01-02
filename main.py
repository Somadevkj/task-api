from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StrictBool, StrictStr
from supabase_auth.errors import AuthError
from fastapi import Depends, FastAPI, Header, Request, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


import repository
import auth

app = FastAPI(title="Task API", version="1.0")
repository.init_db()
auth.check_connection()


class NewTask(BaseModel):
    title: StrictStr

    model_config = {"json_schema_extra": {"examples": [{"title": "Buy milk"}]}}


class TaskUpdate(BaseModel):
    title: StrictStr | None = None
    done: StrictBool | None = None

    model_config = {
        "json_schema_extra": {"examples": [{"title": "Buy oat milk", "done": True}]}
    }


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
    return repository.list_tasks()


@app.get("/tasks/{task_id}", summary="Get one task", responses={**NOT_FOUND, **BAD_REQUEST})
def get_task(task_id: int):
    task = repository.get_task(task_id)
    if task is None:
        return error(404, f"Task {task_id} not found")
    return task


@app.post("/tasks", status_code=201, summary="Create a task", responses=BAD_REQUEST)
def create_task(body: NewTask):
    title = body.title.strip()
    if not title:
        return error(400, "Title must not be empty")
    return repository.create_task(title)


@app.put("/tasks/{task_id}", summary="Update a task", responses={**NOT_FOUND, **BAD_REQUEST})
def update_task(task_id: int, body: TaskUpdate):
    task = repository.get_task(task_id)
    if task is None:
        return error(404, f"Task {task_id} not found")
    if body.title is None and body.done is None:
        return error(400, "Send a title and/or done")
    if body.title is not None and not body.title.strip():
        return error(400, "Title must not be empty")
    title = body.title.strip() if body.title is not None else task["title"]
    done = body.done if body.done is not None else task["done"]
    return repository.update_task(task_id, title, done)


@app.delete("/tasks/{task_id}", status_code=204, summary="Delete a task", responses={**NOT_FOUND, **BAD_REQUEST})
def delete_task(task_id: int):
    if not repository.delete_task(task_id):
        return error(404, f"Task {task_id} not found")
    return Response(status_code=204)



@app.get("/public/info", summary="Public information")
def public_info():
    return {"message": "Welcome stranger! This info is public."}


class AuthFailed(Exception):
    def __init__(self, message):
        self.message = message


@app.exception_handler(AuthFailed)
def auth_failed(request: Request, exc: AuthFailed):
    return error(401, exc.message)

bearer = HTTPBearer(auto_error=False)
    
# The guard: runs before any route that depends on it
def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
):
    if credentials is None:
        raise AuthFailed("Access token required")
    token = credentials.credentials
    try:
        result = auth.new_client().auth.get_user(token)
    except AuthError:
        raise AuthFailed("Invalid or expired token")
    if result is None or result.user is None:
        raise AuthFailed("Invalid or expired token")
    return {"user": result.user, "token": token}


@app.get("/protected/profile", summary="Private profile")
def profile(session=Depends(current_user)):
    user = session["user"]
    return {"id": user.id, "email": user.email, "created_at": user.created_at}


@app.get("/protected/dashboard", summary="Private dashboard")
def dashboard(session=Depends(current_user)):
    return {"message": f"Welcome to your dashboard, {session['user'].email}"}


@app.post("/auth/logout", status_code=204, summary="Log out")
def logout(session=Depends(current_user)):
    auth.new_client().auth.admin.sign_out(session["token"])
    return Response(status_code=204)

class Credentials(BaseModel):
    email: str | None = None
    password: str | None = None


@app.post("/auth/signup", status_code=201, summary="Create an account", responses=BAD_REQUEST)
def signup(body: Credentials):
    if not body.email or not body.password:
        return error(400, "Email and password are required")
    try:
        result = auth.new_client().auth.sign_up(
            {"email": body.email, "password": body.password}
        )
    except AuthError as exc:
        return error(400, exc.message)
    return result.user.model_dump(mode="json")


@app.post("/auth/login", summary="Log in", responses=BAD_REQUEST)
def login(body: Credentials):
    if not body.email or not body.password:
        return error(400, "Email and password are required")
    try:
        result = auth.new_client().auth.sign_in_with_password(
            {"email": body.email, "password": body.password}
        )
    except AuthError:
        return error(401, "Invalid login credentials")
    return {
        "access_token": result.session.access_token,
        "refresh_token": result.session.refresh_token,
    }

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