from datetime import date

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from risk_api.db import Base


class Vessel(Base):
    __tablename__ = "vessels"

    imo: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    name: Mapped[str] = mapped_column(String(120))
    flag: Mapped[str] = mapped_column(String(2))
    built_year: Mapped[int]

    detentions: Mapped[list["Detention"]] = relationship(
        back_populates="vessel", cascade="all, delete-orphan"
    )
    port_calls: Mapped[list["PortCall"]] = relationship(
        back_populates="vessel", cascade="all, delete-orphan"
    )
    sanctions_hits: Mapped[list["SanctionsHit"]] = relationship(
        back_populates="vessel", cascade="all, delete-orphan"
    )
    flag_changes: Mapped[list["FlagChange"]] = relationship(
        back_populates="vessel", cascade="all, delete-orphan"
    )


class Detention(Base):
    __tablename__ = "detentions"

    id: Mapped[int] = mapped_column(primary_key=True)
    vessel_imo: Mapped[int] = mapped_column(ForeignKey("vessels.imo"), index=True)
    detained_on: Mapped[date]
    port: Mapped[str] = mapped_column(String(5))
    reason: Mapped[str] = mapped_column(String(500))

    vessel: Mapped[Vessel] = relationship(back_populates="detentions")


class PortCall(Base):
    __tablename__ = "port_calls"

    id: Mapped[int] = mapped_column(primary_key=True)
    vessel_imo: Mapped[int] = mapped_column(ForeignKey("vessels.imo"), index=True)
    port: Mapped[str] = mapped_column(String(5))
    arrived_on: Mapped[date]
    departed_on: Mapped[date | None]

    vessel: Mapped[Vessel] = relationship(back_populates="port_calls")


class SanctionsHit(Base):
    __tablename__ = "sanctions_hits"

    id: Mapped[int] = mapped_column(primary_key=True)
    vessel_imo: Mapped[int] = mapped_column(ForeignKey("vessels.imo"), index=True)
    list_name: Mapped[str] = mapped_column(String(80))
    listed_on: Mapped[date]
    delisted_on: Mapped[date | None]

    vessel: Mapped[Vessel] = relationship(back_populates="sanctions_hits")


class FlagChange(Base):
    __tablename__ = "flag_changes"

    id: Mapped[int] = mapped_column(primary_key=True)
    vessel_imo: Mapped[int] = mapped_column(ForeignKey("vessels.imo"), index=True)
    changed_on: Mapped[date]
    from_flag: Mapped[str] = mapped_column(String(2))
    to_flag: Mapped[str] = mapped_column(String(2))

    vessel: Mapped[Vessel] = relationship(back_populates="flag_changes")


class WatchlistEntry(Base):
    __tablename__ = "watchlist"

    vessel_imo: Mapped[int] = mapped_column(ForeignKey("vessels.imo"), primary_key=True)
    note: Mapped[str] = mapped_column(String(500), default="")

    vessel: Mapped[Vessel] = relationship()
