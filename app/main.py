from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .db import Base, engine, get_db
from .models import (
    ClassificationResult,
    Group,
    GroupCreate,
    GroupDetail,
    GroupUpdate,
    Match,
    MatchCreate,
    MatchUpdate,
    SeedResult,
    SimulationResult,
    StandingRow,
    Team,
    TeamCreate,
    TeamUpdate,
)
from .orm import GroupORM, MatchORM, TeamORM, group_teams
from .services import (
    clear_competition_data,
    compute_all_standings,
    compute_group_standings,
    compute_qualified_teams,
    generate_group_matches,
    get_group_or_404,
    get_match_or_404,
    get_team_or_404,
    group_schema,
    group_detail_schema,
    match_schema,
    simulate_group_phase,
    simulate_match,
    team_schema,
    validate_country_code_available,
    validate_group_code_available,
    validate_group_can_be_deleted,
    validate_group_team_ids,
    validate_match_belongs_to_group,
    validate_team_can_be_deleted,
    validate_teams_not_in_other_groups,
)


app = FastAPI(
    title="API funcional de simulación Mundial 2026",
    version="1.1.0",
    description="CRUD, simulación y clasificación para la fase de grupos del Mundial 2026.",
)

EQUIPOS_DEMO = [
    ("Mexico", "MEX"),
    ("Estados Unidos", "USA"),
    ("Canada", "CAN"),
    ("Argentina", "ARG"),
    ("Brasil", "BRA"),
    ("Uruguay", "URU"),
    ("Chile", "CHI"),
    ("Colombia", "COL"),
    ("Peru", "PER"),
    ("Ecuador", "ECU"),
    ("Paraguay", "PAR"),
    ("Bolivia", "BOL"),
    ("Venezuela", "VEN"),
    ("Panama", "PAN"),
    ("Costa Rica", "CRC"),
    ("Honduras", "HON"),
    ("El Salvador", "SLV"),
    ("Guatemala", "GUA"),
    ("Jamaica", "JAM"),
    ("Haiti", "HTI"),
    ("Republica Dominicana", "DOM"),
    ("Trinidad y Tobago", "TRI"),
    ("Inglaterra", "ENG"),
    ("Francia", "FRA"),
    ("España", "ESP"),
    ("Alemania", "GER"),
    ("Italia", "ITA"),
    ("Portugal", "POR"),
    ("Paises Bajos", "NED"),
    ("Belgica", "BEL"),
    ("Croacia", "CRO"),
    ("Dinamarca", "DEN"),
    ("Suecia", "SWE"),
    ("Noruega", "NOR"),
    ("Suiza", "SUI"),
    ("Polonia", "POL"),
    ("Austria", "AUT"),
    ("Turquia", "TUR"),
    ("Marruecos", "MAR"),
    ("Senegal", "SEN"),
    ("Nigeria", "NGR"),
    ("Ghana", "GHA"),
    ("Japon", "JPN"),
    ("Corea del Sur", "KOR"),
    ("Australia", "AUS"),
    ("Arabia Saudita", "KSA"),
    ("Qatar", "QAT"),
    ("Nueva Zelanda", "NZL"),
]


@app.exception_handler(HTTPException)
def http_exception_handler(_: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


@app.exception_handler(RequestValidationError)
def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"error": "Validacion fallida", "details": exc.errors()})


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "SimMundial2026 API is running"}


@app.post("/rebuild-groups", response_model=SeedResult)
def seed_demo_data(db: Session = Depends(get_db)) -> SeedResult:
    Base.metadata.create_all(bind=engine)
    clear_competition_data(db)

    equipos_existentes = db.scalars(
        select(TeamORM).where(TeamORM.country_code.in_([codigo for _, codigo in EQUIPOS_DEMO]))
    ).all()
    mapa_equipos = {equipo.country_code: equipo for equipo in equipos_existentes}

    if len(mapa_equipos) < len(EQUIPOS_DEMO):
        raise HTTPException(
            status_code=400,
            detail="Faltan selecciones base. Debes tener cargados los 48 paises de ejemplo antes de usar la semilla.",
        )

    equipos = [mapa_equipos[codigo_pais] for _, codigo_pais in EQUIPOS_DEMO]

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


@app.post("/teams", response_model=Team, status_code=status.HTTP_201_CREATED)
def create_team(payload: TeamCreate, db: Session = Depends(get_db)) -> Team:
    validate_country_code_available(db, payload.codigo_pais)
    team = TeamORM(name=payload.name, country_code=payload.codigo_pais)
    db.add(team)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail="Country code already exists") from exc
    db.refresh(team)
    return team_schema(team)


@app.get("/teams", response_model=list[Team])
def list_teams(db: Session = Depends(get_db)) -> list[Team]:
    teams = db.scalars(select(TeamORM).order_by(TeamORM.id)).all()
    return [team_schema(team) for team in teams]


@app.get("/teams/{team_id}", response_model=Team)
def get_team(team_id: int, db: Session = Depends(get_db)) -> Team:
    return team_schema(get_team_or_404(db, team_id))


@app.put("/teams/{team_id}", response_model=Team)
def update_team(team_id: int, payload: TeamUpdate, db: Session = Depends(get_db)) -> Team:
    team = get_team_or_404(db, team_id)
    updates = payload.model_dump(exclude_unset=True)
    if "codigo_pais" in updates:
        validate_country_code_available(db, updates["codigo_pais"], team_id=team_id)
        updates["country_code"] = updates.pop("codigo_pais")
    for key, value in updates.items():
        setattr(team, key, value)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail="Country code already exists") from exc
    db.refresh(team)
    return team_schema(team)


@app.delete("/teams/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_team(team_id: int, db: Session = Depends(get_db)) -> None:
    get_team_or_404(db, team_id)
    validate_team_can_be_deleted(db, team_id)
    db.execute(delete(TeamORM).where(TeamORM.id == team_id))
    db.commit()


@app.post("/groups", response_model=Group, status_code=status.HTTP_201_CREATED)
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


@app.get("/groups", response_model=list[GroupDetail])
def list_groups(db: Session = Depends(get_db)) -> list[GroupDetail]:
    groups = db.scalars(select(GroupORM).order_by(GroupORM.id)).all()
    return [group_detail_schema(group) for group in groups]


@app.get("/groups/{group_id}", response_model=GroupDetail)
def get_group(group_id: int, db: Session = Depends(get_db)) -> GroupDetail:
    return group_detail_schema(get_group_or_404(db, group_id))


@app.put("/groups/{group_id}", response_model=Group)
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


@app.delete("/groups/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group(group_id: int, db: Session = Depends(get_db)) -> None:
    get_group_or_404(db, group_id)
    validate_group_can_be_deleted(db, group_id)
    db.execute(delete(GroupORM).where(GroupORM.id == group_id))
    db.commit()


@app.post("/matches", response_model=Match, status_code=status.HTTP_201_CREATED)
def create_match(payload: MatchCreate, db: Session = Depends(get_db)) -> Match:
    validate_match_belongs_to_group(db, payload.group_id, payload.home_team_id, payload.away_team_id)
    match = MatchORM(**payload.model_dump())
    db.add(match)
    db.commit()
    db.refresh(match)
    return match_schema(match)


@app.get("/matches", response_model=list[Match])
def list_matches(db: Session = Depends(get_db)) -> list[Match]:
    matches = db.scalars(select(MatchORM).order_by(MatchORM.id)).all()
    return [match_schema(match) for match in matches]


@app.get("/matches/{match_id}", response_model=Match)
def get_match(match_id: int, db: Session = Depends(get_db)) -> Match:
    return match_schema(get_match_or_404(db, match_id))


@app.put("/matches/{match_id}", response_model=Match)
def update_match(match_id: int, payload: MatchUpdate, db: Session = Depends(get_db)) -> Match:
    match = get_match_or_404(db, match_id)
    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(match, key, value)
    db.commit()
    db.refresh(match)
    return match_schema(match)


@app.delete("/matches/{match_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_match(match_id: int, db: Session = Depends(get_db)) -> None:
    get_match_or_404(db, match_id)
    db.execute(delete(MatchORM).where(MatchORM.id == match_id))
    db.commit()


@app.post("/simulation/groups", response_model=SimulationResult)
def simulate_groups(db: Session = Depends(get_db)) -> SimulationResult:
    simulated, groups_updated = simulate_group_phase(db)
    return SimulationResult(simulated_matches=simulated, groups_updated=groups_updated)


@app.post("/groups/{group_id}/simulate", response_model=list[Match])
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


@app.get("/groups/{group_id}/standings", response_model=list[StandingRow])
def get_group_standings(group_id: int, db: Session = Depends(get_db)) -> list[StandingRow]:
    return compute_group_standings(db, group_id)


@app.get("/standings", response_model=list[StandingRow])
def get_all_standings(db: Session = Depends(get_db)) -> list[StandingRow]:
    return compute_all_standings(db)


@app.get("/classification/qualified", response_model=ClassificationResult)
def get_qualified_teams(db: Session = Depends(get_db)) -> ClassificationResult:
    return compute_qualified_teams(db)
