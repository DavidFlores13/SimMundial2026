from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Team, TeamCreate, TeamUpdate
from ..orm import TeamORM
from ..services import (
    normalize_country_code,
    team_schema,
    get_team_or_404,
    validate_country_code_available,
    validate_team_can_be_deleted,
)

router = APIRouter(prefix="/teams", tags=["teams"])


@router.post("/", response_model=Team, status_code=status.HTTP_201_CREATED)
def create_team(payload: TeamCreate, db: Session = Depends(get_db)) -> Team:
    codigo = normalize_country_code(payload.codigo_pais)
    validate_country_code_available(db, codigo)
    team = TeamORM(name=payload.name, country_code=codigo)
    db.add(team)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail="Country code already exists") from exc
    db.refresh(team)
    return team_schema(team)


@router.get("/", response_model=list[Team])
def list_teams(db: Session = Depends(get_db)) -> list[Team]:
    teams = db.scalars(select(TeamORM).order_by(TeamORM.id)).all()
    return [team_schema(team) for team in teams]


@router.get("/{team_id}", response_model=Team)
def get_team(team_id: int, db: Session = Depends(get_db)) -> Team:
    return team_schema(get_team_or_404(db, team_id))


@router.put("/{team_id}", response_model=Team)
def update_team(team_id: int, payload: TeamUpdate, db: Session = Depends(get_db)) -> Team:
    team = get_team_or_404(db, team_id)
    updates = payload.model_dump(exclude_unset=True)
    if "codigo_pais" in updates:
        codigo = normalize_country_code(updates["codigo_pais"])
        validate_country_code_available(db, codigo, team_id=team_id)
        updates["country_code"] = codigo
        updates.pop("codigo_pais")
    for key, value in updates.items():
        setattr(team, key, value)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail="Country code already exists") from exc
    db.refresh(team)
    return team_schema(team)


@router.delete("/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_team(team_id: int, db: Session = Depends(get_db)) -> None:
    get_team_or_404(db, team_id)
    validate_team_can_be_deleted(db, team_id)
    db.execute(delete(TeamORM).where(TeamORM.id == team_id))
    db.commit()
