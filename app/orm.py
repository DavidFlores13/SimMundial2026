from __future__ import annotations

from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Table, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


group_teams = Table(
    "group_teams",
    Base.metadata,
    Column("group_id", ForeignKey("groups.id", ondelete="CASCADE"), primary_key=True),
    Column("team_id", ForeignKey("teams.id", ondelete="CASCADE"), primary_key=True),
)


class TeamORM(Base):
    __tablename__ = "teams"
    __table_args__ = (
        UniqueConstraint("country_code", name="uq_team_country_code"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    country_code: Mapped[str] = mapped_column(String(3), nullable=False)

    groups: Mapped[list["GroupORM"]] = relationship(
        "GroupORM",
        secondary=group_teams,
        back_populates="teams",
    )


class GroupORM(Base):
    __tablename__ = "groups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    code: Mapped[str] = mapped_column(String(1), nullable=False, unique=True, index=True)
    name: Mapped[str | None] = mapped_column(String(100), nullable=True)

    teams: Mapped[list[TeamORM]] = relationship(
        "TeamORM",
        secondary=group_teams,
        back_populates="groups",
    )
    matches: Mapped[list["MatchORM"]] = relationship(
        "MatchORM",
        back_populates="group",
        cascade="all, delete-orphan",
    )


class MatchORM(Base):
    __tablename__ = "matches"
    __table_args__ = (
        UniqueConstraint("group_id", "home_team_id", "away_team_id", name="uq_group_home_away"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    group_id: Mapped[int] = mapped_column(ForeignKey("groups.id", ondelete="CASCADE"), nullable=False, index=True)
    home_team_id: Mapped[int] = mapped_column(ForeignKey("teams.id", ondelete="RESTRICT"), nullable=False, index=True)
    away_team_id: Mapped[int] = mapped_column(ForeignKey("teams.id", ondelete="RESTRICT"), nullable=False, index=True)
    home_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    away_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    played_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    group: Mapped[GroupORM] = relationship("GroupORM", back_populates="matches")
    home_team: Mapped[TeamORM] = relationship("TeamORM", foreign_keys=[home_team_id])
    away_team: Mapped[TeamORM] = relationship("TeamORM", foreign_keys=[away_team_id])
