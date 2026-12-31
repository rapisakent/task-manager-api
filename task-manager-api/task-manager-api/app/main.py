"""Application entry point: run with `uvicorn app.main:app --reload`."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

from . import models  # noqa: F401  (registers the table before create_all)
from .database import Base, engine
from .errors import register_error_handlers
from .routers import tasks


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create missing tables when the server starts."""
    Base.metadata.create_all(engine)
    yield


app = FastAPI(
    title="Task Manager API",
    version="1.0.0",
    description="Create, read, update and delete tasks.",
    lifespan=lifespan,
)
register_error_handlers(app)
app.include_router(tasks.router)


def custom_openapi():
    """Remove FastAPI's default 422 entries, since this API returns 400."""
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    for path in schema["paths"].values():
        for operation in path.values():
            operation["responses"].pop("422", None)
    for name in ("HTTPValidationError", "ValidationError"):
        schema["components"]["schemas"].pop(name, None)
    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi
