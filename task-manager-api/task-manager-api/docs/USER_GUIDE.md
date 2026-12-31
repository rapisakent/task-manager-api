# Task Manager API: User Guide

Author: Kent Rapisa

## 1. Project overview
Students and small teams lose track of work spread across chats and notebooks. This API keeps tasks in one place with a due date, status and priority, so any app can create, view, update and delete them.

### Stage 1 checklist
- **API idea:** Task Manager API (problem described above)
- **Primary resource:** task (`tasks`)
- **Fields:** id, title, description, due_date, status, priority, created_at, updated_at
- **Planned endpoints:**
  - Create: `POST /api/v1/tasks`
  - Read: `GET /api/v1/tasks` and `GET /api/v1/tasks/{task_id}`
  - Update: `PUT /api/v1/tasks/{task_id}`
  - Delete: `DELETE /api/v1/tasks/{task_id}`

## 2. Architecture

```mermaid
flowchart LR
    C["Client (Swagger UI / Postman)"] -->|HTTP + JSON| S["API Server (FastAPI)"]
    S -->|SQLAlchemy| D[("Database (SQLite)")]
    D --> S
    S --> C
```

## 3. Setup
You need Python 3.10 or newer and Git.

```bash
git clone https://github.com/rapisakent/task-manager-api.git
cd task-manager-api
python -m venv .venv
```

Activate the environment:

- Windows: `.venv\Scripts\activate`
- macOS/Linux: `source .venv/bin/activate`

On macOS/Linux, use `python3` if `python` is not found.

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Run the tests with `python -m pytest`.

## 4. Endpoint reference
Base URL: `http://127.0.0.1:8000`. Send bodies as `Content-Type: application/json`.

### Fields
| Field | Rules |
|---|---|
| title | Required, 1-100 characters |
| description | Optional, up to 500 characters |
| due_date | Optional, `YYYY-MM-DD` |
| status | `pending` (default), `in_progress`, `completed` |
| priority | `low`, `medium` (default), `high` |

`id`, `created_at` and `updated_at` are set by the server. Sending them returns 400.

### Task object
Returned by create, get and update:

```json
{
  "title": "Finish API project",
  "description": "Write the user guide",
  "due_date": "2027-01-15",
  "status": "pending",
  "priority": "high",
  "id": 1,
  "created_at": "2026-12-30T13:00:00Z",
  "updated_at": "2026-12-30T13:00:00Z"
}
```

### Create: `POST /api/v1/tasks`
Request:

```json
{
  "title": "Finish API project",
  "description": "Write the user guide",
  "due_date": "2027-01-15",
  "priority": "high"
}
```

Response: `201 Created`, the task object, and a `Location: /api/v1/tasks/1` header.

Error `400` (missing title):

```json
{"error": {"code": "BAD_REQUEST", "message": "Request validation failed",
  "details": [{"field": "body.title", "message": "Field required"}]}}
```

### List: `GET /api/v1/tasks`
No body. Optional filter: `?status=completed`.

Response: `200 OK` with an array of task objects (`[]` if there are none).

Error `400`: an unknown status, such as `?status=done`.

### Get one: `GET /api/v1/tasks/{task_id}`
No body. Response: `200 OK` with the task object.

Errors: `400` for an invalid id such as `abc` or `0`, and `404`:

```json
{"error": {"code": "NOT_FOUND", "message": "Task 9 not found", "details": []}}
```

### Update: `PUT /api/v1/tasks/{task_id}`
This replaces the whole task. Omitted optional fields return to their defaults.

```json
{
  "title": "Finish API project",
  "status": "completed",
  "priority": "high"
}
```

Response: `200 OK` with the updated task (`description` and `due_date` become `null` here).

Errors: `400` for invalid input, `404` if the task does not exist (same format as above).

### Delete: `DELETE /api/v1/tasks/{task_id}`
No body. Response: `204 No Content` with an empty body.

Errors: `400` for an invalid id, `404` if the task does not exist.

### Other errors
An unknown URL returns `404`. A wrong method, such as `PATCH`, returns `405` with code `METHOD_NOT_ALLOWED`.

## 5. API design choices
- **Plural nouns** (`/tasks`): the URL names the resource.
- **Versioning** (`/api/v1`): future changes can go in `/api/v2` without breaking existing clients.
- **HTTP methods instead of action words:** `DELETE /tasks/1`, not `/deleteTask?id=1`.
- **Status codes:** 200 success, 201 created, 204 deleted, 400 invalid input, 404 not found, 405 wrong method.
- **PUT as full replacement:** the result depends only on the request body.
- **One error format:** clients handle every error the same way.

## 6. Postman demo
Start the server, then send these in order. For bodies, choose **Body > raw > JSON**.

| Step | Request | Body | Expected |
|---|---|---|---|
| 1. Create | POST `/api/v1/tasks` | `{"title": "Demo task"}` | 201 |
| 2. List | GET `/api/v1/tasks` | none | 200 |
| 3. Get | GET `/api/v1/tasks/1` | none | 200 |
| 4. Update | PUT `/api/v1/tasks/1` | `{"title": "Demo task", "status": "completed"}` | 200 |
| 5. Delete | DELETE `/api/v1/tasks/1` | none | 204 |
| 6. Invalid | POST `/api/v1/tasks` | `{}` | 400 |
| 7. Missing | GET `/api/v1/tasks/999` | none | 404 |

If your database already has tasks, use the `id` returned by step 1.

## 7. Interactive documentation
- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI file: [openapi.json](openapi.json), regenerated with `python -m scripts.export_openapi`
