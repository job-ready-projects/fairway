import csv
import io
from datetime import UTC, date, datetime
from typing import Annotated

from fastapi import APIRouter, Query
from fastapi.responses import PlainTextResponse
from sqlalchemy import select

from risk_api.api.deps import SessionDep
from risk_api.api.scores import snapshot_of
from risk_api.models import Vessel
from risk_api.rules.scoring import score_vessel

router = APIRouter(prefix="/exports", tags=["exports"])

COLUMNS = ("imo", "name", "flag", "built_year", "score", "band")
FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def neutralise_formula(value: str) -> str:
    """Stop spreadsheet apps from running cell text as a formula (CSV injection)."""
    return "'" + value if value.startswith(FORMULA_PREFIXES) else value


@router.get("/vessels.csv", response_class=PlainTextResponse)
def export_vessels_csv(
    session: SessionDep,
    as_of: Annotated[date | None, Query()] = None,
) -> PlainTextResponse:
    """Every vessel with its score, one row per vessel, ordered by IMO."""
    day = as_of or datetime.now(UTC).date()
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerow(COLUMNS)
    for vessel in session.scalars(select(Vessel).order_by(Vessel.imo)):
        result = score_vessel(snapshot_of(vessel), day)
        row = (
            vessel.imo,
            neutralise_formula(vessel.name),
            vessel.flag,
            vessel.built_year,
            result.score,
            result.band.value,
        )
        writer.writerow(row)
    return PlainTextResponse(
        buffer.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="vessels.csv"'},
    )
