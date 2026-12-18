from collections.abc import Iterator
from datetime import UTC, date, datetime
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from risk_api.db import session_scope
from risk_api.models import Vessel


def get_session(request: Request) -> Iterator[Session]:
    yield from session_scope(request.app.state.session_factory)


SessionDep = Annotated[Session, Depends(get_session)]


def get_today() -> date:
    """Today's date in UTC. Endpoints use this, never the clock directly, so tests can pin it."""
    return datetime.now(UTC).date()


TodayDep = Annotated[date, Depends(get_today)]


def get_vessel(imo: int, session: SessionDep) -> Vessel:
    vessel = session.get(Vessel, imo)
    if vessel is None:
        raise HTTPException(status_code=404, detail=f"vessel {imo} not found")
    return vessel


VesselDep = Annotated[Vessel, Depends(get_vessel)]
