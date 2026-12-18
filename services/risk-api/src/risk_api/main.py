from fastapi import FastAPI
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
from risk_api.config import database_url
from risk_api.db import make_engine, make_session_factory


def create_app(engine: Engine | None = None) -> FastAPI:
    app = FastAPI(title="Fairway Risk API", version="0.1.0")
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
