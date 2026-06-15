from fastapi import APIRouter, Depends
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Group, GroupCreate, GroupDetail, GroupUpdate, Match, StandingRow
from ..orm import GroupORM, MatchORM, TeamORM
from ..services import (
    compute_group_standings,
    generate_group_matches,
    get_group_or_404,
    group_schema,
    group_detail_schema,
    match_schema,
    validate_group_code_available,
    validate_group_team_ids,
    validate_teams_not_in_other_groups,
    simulate_match,
)

router = APIRouter(prefix="/groups", tags=["groups"])


@router.post("/", response_model=Group, status_code=201)
def create_group(payload: GroupCreate, db: Session = Depends(get_db)) -> Group:
    validate_group_code_available(db, payload.codigo_grupo)
    validate_group_team_ids(db, payload.team_ids)
    validate_teams_not_in_other_groups(db, payload.team_ids)
    equipos = db.scalars(select(TeamORM).where(TeamORM.id.in_(payload.team_ids))).all()
    mapa_equipos = {equipo.id: equipo for equipo in equipos}
    group = GroupORM(
        code=payload.codigo_grupo,
        name=payload.name,
        teams=[mapa_equipos[team_id] for team_id in payload.team_ids],
    )
    db.add(group)
    db.flush()
    generate_group_matches(db, group)
    db.commit()
    db.refresh(group)
    return group_schema(group)


@router.get("/", response_model=list[GroupDetail])
def list_groups(db: Session = Depends(get_db)) -> list[GroupDetail]:
    groups = db.scalars(select(GroupORM).order_by(GroupORM.id)).all()
    return [group_detail_schema(group) for group in groups]


@router.get("/{group_id}", response_model=GroupDetail)
def get_group(group_id: int, db: Session = Depends(get_db)) -> GroupDetail:
    return group_detail_schema(get_group_or_404(db, group_id))


@router.put("/{group_id}", response_model=Group)
def update_group(group_id: int, payload: GroupUpdate, db: Session = Depends(get_db)) -> Group:
    group = get_group_or_404(db, group_id)
    updates = payload.model_dump(exclude_unset=True)
    if "team_ids" in updates and updates["team_ids"] is not None:
        ids_equipos = updates["team_ids"]
        validate_group_team_ids(db, ids_equipos)
        validate_teams_not_in_other_groups(db, ids_equipos, group_id=group_id)
        equipos = db.scalars(select(TeamORM).where(TeamORM.id.in_(ids_equipos))).all()
        mapa_equipos = {equipo.id: equipo for equipo in equipos}
        group.teams = [mapa_equipos[team_id] for team_id in ids_equipos]
        db.execute(delete(MatchORM).where(MatchORM.group_id == group_id))
        db.flush()
        generate_group_matches(db, group)
        del updates["team_ids"]
    for key, value in updates.items():
        setattr(group, key, value)
    db.commit()
    db.refresh(group)
    return group_schema(group)


@router.delete("/{group_id}", status_code=204)
def delete_group(group_id: int, db: Session = Depends(get_db)) -> None:
    group = get_group_or_404(db, group_id)
    db.delete(group)
    db.commit()


@router.post("/{group_id}/simulate", response_model=list[Match])
def simulate_single_group(group_id: int, db: Session = Depends(get_db)) -> list[Match]:
    group = get_group_or_404(db, group_id)
    generate_group_matches(db, group)
    db.flush()

    partidos = db.scalars(select(MatchORM).where(MatchORM.group_id == group.id)).all()
    for partido in partidos:
        if partido.home_score is None or partido.away_score is None:
            simulate_match(db, partido)
    db.commit()
    return [match_schema(partido) for partido in partidos]


@router.get("/{group_id}/standings", response_model=list[StandingRow])
def get_group_standings(group_id: int, db: Session = Depends(get_db)) -> list[StandingRow]:
    return compute_group_standings(db, group_id)
