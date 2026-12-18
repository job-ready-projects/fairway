import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_committed_openapi_spec_is_current() -> None:
    spec = importlib.util.spec_from_file_location(
        "export_openapi", ROOT / "scripts/export_openapi.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    committed = (ROOT / "openapi.json").read_text()
    assert committed == module.render_spec(), (
        "openapi.json is stale: run `uv run python scripts/export_openapi.py`"
    )
