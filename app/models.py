from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field


GroupCode = Literal[
    "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L"
]


class TeamBase(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    codigo_pais: str = Field(
        min_length=2,
        max_length=3,
        validation_alias=AliasChoices("codigo_pais", "country_code"),
        serialization_alias="codigo_pais",
        description="Codigo corto del pais/equipo",
    )


class TeamCreate(TeamBase):
    pass


class TeamUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    codigo_pais: str | None = Field(
        default=None,
        min_length=2,
        max_length=3,
        validation_alias=AliasChoices("codigo_pais", "country_code"),
        serialization_alias="codigo_pais",
    )


class Team(TeamBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class GroupBase(BaseModel):
    codigo_grupo: GroupCode = Field(
        validation_alias=AliasChoices("codigo_grupo", "code"),
        serialization_alias="codigo_grupo",
    )
    name: str | None = Field(default=None, max_length=100)
    team_ids: list[int] = Field(default_factory=list)


class GroupCreate(GroupBase):
    pass


class GroupUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=100)
    team_ids: list[int] | None = None


class Group(GroupBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class GroupDetail(GroupBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    teams: list[Team]


class MatchBase(BaseModel):
    group_id: int
    home_team_id: int
    away_team_id: int
    home_score: int | None = Field(default=None, ge=0, le=30)
    away_score: int | None = Field(default=None, ge=0, le=30)
    played_at: datetime | None = None


class MatchCreate(MatchBase):
    pass


class MatchUpdate(BaseModel):
    home_score: int | None = Field(default=None, ge=0, le=30)
    away_score: int | None = Field(default=None, ge=0, le=30)
    played_at: datetime | None = None


class Match(MatchBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class StandingRow(BaseModel):
    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    team_id: int
    team_name: str
    group_id: int
    codigo_grupo: str = Field(
        validation_alias=AliasChoices("codigo_grupo", "group_code"),
        serialization_alias="codigo_grupo",
    )
    position: int
    played: int
    wins: int
    draws: int
    losses: int
    goals_for: int
    goals_against: int
    goal_difference: int = Field(alias="gd")
    points: int


class QualifiedTeam(BaseModel):
    row: StandingRow
    category: Literal["primer_lugar", "segundo_lugar", "mejor_tercero"]


class SimulationResult(BaseModel):
    simulated_matches: int
    groups_updated: int


class SeedResult(BaseModel):
    teams_used: int
    groups_created: int
    matches_created: int


class SeedTeamsResult(BaseModel):
    teams_created: int
    teams_total: int


class ClassificationResult(BaseModel):
    primeros_lugares: list[QualifiedTeam]
    segundos_lugares: list[QualifiedTeam]
    mejores_terceros: list[QualifiedTeam]
    qualified_teams: list[QualifiedTeam]
