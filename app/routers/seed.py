from fastapi import APIRouter, Depends
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from ..constants import EQUIPOS_DEMO
from ..db import Base, engine, get_db
from ..models import SeedResult, SeedTeamsResult
from ..orm import GroupORM, MatchORM, TeamORM
from ..services import (
    clear_competition_data,
    generate_group_matches,
    normalize_country_code,
    validate_group_code_available,
    validate_group_team_ids,
    validate_teams_not_in_other_groups,
)

router = APIRouter(tags=["seed"])


@router.post("/seed-teams", response_model=SeedTeamsResult)
def seed_teams(db: Session = Depends(get_db)) -> SeedTeamsResult:
    Base.metadata.create_all(bind=engine)

    existing_codes = [normalize_country_code(codigo) for _, codigo in EQUIPOS_DEMO]
    equipos_existentes = db.scalars(
        select(TeamORM).where(func.upper(TeamORM.country_code).in_(existing_codes))
    ).all()
    mapa_equipos = {equipo.country_code: equipo for equipo in equipos_existentes}

    teams_created = 0
    for nombre, codigo in EQUIPOS_DEMO:
        codigo_normalizado = normalize_country_code(codigo)
        if codigo_normalizado not in mapa_equipos:
            equipo = TeamORM(name=nombre, country_code=codigo_normalizado)
            db.add(equipo)
            db.flush()
            mapa_equipos[codigo_normalizado] = equipo
            teams_created += 1

    db.commit()
    return SeedTeamsResult(teams_created=teams_created, teams_total=len(EQUIPOS_DEMO))


@router.post("/rebuild-groups", response_model=SeedResult)
def rebuild_groups(db: Session = Depends(get_db)) -> SeedResult:
    Base.metadata.create_all(bind=engine)

    existing_codes = [normalize_country_code(codigo) for _, codigo in EQUIPOS_DEMO]
    equipos_existentes = db.scalars(
        select(TeamORM).where(func.upper(TeamORM.country_code).in_(existing_codes))
    ).all()
    mapa_equipos = {equipo.country_code: equipo for equipo in equipos_existentes}

    for nombre, codigo in EQUIPOS_DEMO:
        codigo_normalizado = normalize_country_code(codigo)
        if codigo_normalizado not in mapa_equipos:
            equipo = TeamORM(name=nombre, country_code=codigo_normalizado)
            db.add(equipo)
            db.flush()
            mapa_equipos[codigo_normalizado] = equipo

    clear_competition_data(db)

    equipos = [mapa_equipos[normalize_country_code(codigo_pais)] for _, codigo_pais in EQUIPOS_DEMO]
    codigos_grupo = list("ABCDEFGHIJKL")
    grupos: list[GroupORM] = []
    for indice, codigo_grupo in enumerate(codigos_grupo):
        bloque_equipos = equipos[indice * 4 : (indice + 1) * 4]
        validate_group_code_available(db, codigo_grupo)
        validate_teams_not_in_other_groups(db, [equipo.id for equipo in bloque_equipos])
        grupo = GroupORM(code=codigo_grupo, name=f"Grupo {codigo_grupo}", teams=bloque_equipos)
        validate_group_team_ids(db, [equipo.id for equipo in bloque_equipos])
        db.add(grupo)
        grupos.append(grupo)

    db.flush()
    for grupo in grupos:
        generate_group_matches(db, grupo)

    db.commit()
    matches_created = len(db.scalars(select(MatchORM)).all())
    return SeedResult(teams_used=len(equipos), groups_created=len(grupos), matches_created=matches_created)
