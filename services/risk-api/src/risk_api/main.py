from fastapi import Depends, FastAPI
from sqlalchemy import Engine

from risk_api.api import (
    batch,
    exports,
    history,
    reference,
    scores,
    stats,
    vessels,
    watchlist,
)
from risk_api.config import api_key as configured_api_key
from risk_api.config import database_url
from risk_api.db import make_engine, make_session_factory
from risk_api.security import require_api_key_for_writes


def create_app(engine: Engine | None = None, api_key: str | None = None) -> FastAPI:
    """Build the app. `api_key` defaults to the FAIRWAY_API_KEY environment variable."""
    app = FastAPI(
        title="Fairway Risk API",
        version="0.1.0",
        dependencies=[Depends(require_api_key_for_writes)],
    )
    app.state.api_key = api_key if api_key is not None else configured_api_key()
    app.state.session_factory = make_session_factory(engine or make_engine(database_url()))

    @app.get("/healthz", tags=["ops"])
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(vessels.router)
    app.include_router(scores.router)
    app.include_router(reference.router)
    app.include_router(batch.router)
    app.include_router(history.router)
    app.include_router(watchlist.router)
    app.include_router(exports.router)
    app.include_router(stats.router)
    return app
