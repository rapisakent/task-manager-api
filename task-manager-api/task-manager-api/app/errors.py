"""Exception handlers that give every error the same JSON format."""
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

CODES = {400: "BAD_REQUEST", 404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}


def error_response(status, message, details=None, headers=None) -> JSONResponse:
    """Build the standard error body."""
    error = {
        "code": CODES.get(status, "ERROR"),
        "message": message,
        "details": details or [],
    }
    return JSONResponse({"error": error}, status_code=status, headers=headers)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def handle_validation(request, exc):
        # FastAPI would send 422 here; this API uses 400.
        details = [
            {"field": ".".join(map(str, e["loc"])), "message": e["msg"]}
            for e in exc.errors()
        ]
        return error_response(400, "Request validation failed", details)

    @app.exception_handler(HTTPException)
    async def handle_http(request, exc):
        # Covers missing tasks, unknown URLs and wrong methods.
        return error_response(exc.status_code, exc.detail, headers=exc.headers)
