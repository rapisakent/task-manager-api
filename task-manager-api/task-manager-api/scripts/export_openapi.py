"""Save the OpenAPI specification: `python -m scripts.export_openapi`."""
import json
from pathlib import Path

from app.main import app

OUTPUT = Path(__file__).resolve().parent.parent / "docs" / "openapi.json"

OUTPUT.write_text(json.dumps(app.openapi(), indent=2), encoding="utf-8")
print(f"Saved {OUTPUT}")
