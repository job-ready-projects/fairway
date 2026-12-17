import os

DEFAULT_DATABASE_URL = "postgresql+psycopg://fairway:fairway@localhost:5432/fairway"


def database_url() -> str:
    return os.environ.get("FAIRWAY_DATABASE_URL", DEFAULT_DATABASE_URL)


def api_key() -> str | None:
    """Key required for writes. Unset or empty means writes are refused."""
    return os.environ.get("FAIRWAY_API_KEY") or None
