"""Starts the API and defines how errors look."""
import os
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from .database import get_db, init_db
from .tickets import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # runs once when the server starts
    yield


app = FastAPI(
    title="Repair Shop Ticket API",
    description="Record and track repair jobs. Deployed automatically!",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(router)


@app.get("/health", tags=["Health"], summary="Check that the API is running")
def health(db=Depends(get_db)):
    db.execute("SELECT 1")  # fails if the database cannot be reached
    # APP_VERSION is set when the Docker image is built
    return {"status": "ok", "version": os.getenv("APP_VERSION", "local")}


@app.exception_handler(RequestValidationError)
async def invalid_input(request, exc):
    """Return 400 (not FastAPI's default 422) with a readable message."""
    first = exc.errors()[0]
    field = ".".join(str(part) for part in first["loc"][1:])
    return JSONResponse(status_code=400, content={"error": f"{field}: {first['msg']}"})


@app.exception_handler(HTTPException)
async def http_error(request, exc):
    """Give 404 and other errors the same {"error": ...} shape."""
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail},
                        headers=exc.headers)


def custom_openapi():
    """Hide the automatic 422 from Swagger, since we return 400 instead."""
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(title=app.title, version=app.version,
                         description=app.description, routes=app.routes)
    for path in schema["paths"].values():
        for operation in path.values():
            operation["responses"].pop("422", None)
    for unused in ("HTTPValidationError", "ValidationError"):
        schema["components"]["schemas"].pop(unused, None)
    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi
