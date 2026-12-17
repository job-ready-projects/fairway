"""Reference data (flag lists, high-risk ports), loaded once from reference.json."""

import json
from dataclasses import dataclass
from functools import cache
from importlib.resources import files


@dataclass(frozen=True)
class ReferenceData:
    white_flags: frozenset[str]
    grey_flags: frozenset[str]
    black_flags: frozenset[str]
    high_risk_ports: frozenset[str]


@cache
def load_reference() -> ReferenceData:
    raw = json.loads(files(__name__).joinpath("reference.json").read_text(encoding="utf-8"))
    lists = raw["flag_lists"]
    return ReferenceData(
        white_flags=frozenset(lists["white"]),
        grey_flags=frozenset(lists["grey"]),
        black_flags=frozenset(lists["black"]),
        high_risk_ports=frozenset(raw["high_risk_ports"]),
    )
