from datetime import UTC, date, datetime
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select

from risk_api.api.deps import SessionDep
from risk_api.api.scores import snapshot_of
from risk_api.models import Vessel, WatchlistEntry
from risk_api.rules.scoring import RiskBand, score_vessel

router = APIRouter(prefix="/watchlist", tags=["watchlist"])


class WatchIn(BaseModel):
    imo: int
    note: str = Field(default="", max_length=500)


class WatchOut(BaseModel):
    imo: int
    name: str
    note: str
    score: int
    band: RiskBand


@router.post("", status_code=201)
def watch_vessel(body: WatchIn, session: SessionDep) -> dict[str, int]:
    if session.get(Vessel, body.imo) is None:
        raise HTTPException(status_code=404, detail=f"vessel {body.imo} not found")
    if session.get(WatchlistEntry, body.imo) is not None:
        raise HTTPException(status_code=409, detail=f"vessel {body.imo} is already watched")
    session.add(WatchlistEntry(vessel_imo=body.imo, note=body.note))
    session.flush()
    return {"imo": body.imo}


@router.get("", response_model=list[WatchOut])
def read_watchlist(
    session: SessionDep,
    as_of: Annotated[date | None, Query()] = None,
) -> list[WatchOut]:
    """Watched vessels with their current score, highest risk first."""
    day = as_of or datetime.now(UTC).date()
    rows = []
    for entry in session.scalars(select(WatchlistEntry)):
        result = score_vessel(snapshot_of(entry.vessel), day)
        rows.append(
            WatchOut(
                imo=entry.vessel_imo,
                name=entry.vessel.name,
                note=entry.note,
                score=result.score,
                band=result.band,
            )
        )
    return sorted(rows, key=lambda r: (-r.score, r.imo))


@router.delete("/{imo}", status_code=204)
def unwatch_vessel(imo: int, session: SessionDep) -> None:
    entry = session.get(WatchlistEntry, imo)
    if entry is None:
        raise HTTPException(status_code=404, detail=f"vessel {imo} is not on the watchlist")
    session.delete(entry)
