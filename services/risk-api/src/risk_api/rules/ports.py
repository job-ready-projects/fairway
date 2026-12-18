"""High-risk port reference data (UN/LOCODE). Illustrative, not authoritative."""

HIGH_RISK_PORTS = frozenset(
    {
        "IRBND",  # Bandar Abbas
        "SYLTK",  # Latakia
        "KPNAM",  # Nampo
        "RUNVS",  # Novorossiysk
        "VEPLC",  # Puerto la Cruz
        "LYBEN",  # Benghazi
    }
)


def is_high_risk_port(locode: str) -> bool:
    return locode.strip().upper() in HIGH_RISK_PORTS
