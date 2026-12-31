# Task Manager API

A RESTful API to create, read, update and delete tasks, built with FastAPI and SQLite.

## Quick start
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs. Run tests with `python -m pytest`.

See the [User Guide](docs/USER_GUIDE.md) for details.

## Structure
```
app/       API code
tests/     Automated tests
scripts/   OpenAPI export
docs/      User guide and openapi.json
```
