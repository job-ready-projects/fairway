"""Write the risk-api OpenAPI spec to openapi.json (run from services/risk-api)."""

import json
from pathlib import Path

from sqlalchemy import create_engine

from risk_api.main import create_app

SPEC_PATH = Path(__file__).resolve().parent.parent / "openapi.json"


def render_spec() -> str:
    app = create_app(create_engine("sqlite://"))
    return json.dumps(app.openapi(), indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    SPEC_PATH.write_text(render_spec())
    print(f"wrote {SPEC_PATH}")
