"""Flag-state performance lists.

Modelled on the port-state-control idea of white, grey and black lists: flags
whose ships are detained more often than expected land on the grey or black
list. The lists here are illustrative reference data for Fairway, not a copy of
any authority's published list.
"""

from enum import StrEnum


class FlagList(StrEnum):
    WHITE = "white"
    GREY = "grey"
    BLACK = "black"
    UNKNOWN = "unknown"


# ISO 3166-1 alpha-2 codes.
_WHITE = frozenset({"DK", "NO", "GB", "NL", "SG", "JP", "DE", "MH", "LR", "BS", "GR", "MT"})
_GREY = frozenset({"PA", "BZ", "VC", "KN", "CK", "VU", "PW"})
_BLACK = frozenset({"CM", "TG", "KM", "MD", "TZ", "SL"})


def classify_flag(flag: str) -> FlagList:
    code = flag.strip().upper()
    if code in _BLACK:
        return FlagList.BLACK
    if code in _GREY:
        return FlagList.GREY
    if code in _WHITE:
        return FlagList.WHITE
    return FlagList.UNKNOWN
