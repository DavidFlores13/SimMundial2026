from __future__ import annotations

import random
from collections import defaultdict
from datetime import datetime, timezone
from itertools import combinations

from fastapi import HTTPException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from .models import ClassificationResult, Group, GroupDetail, Match, QualifiedTeam, StandingRow, Team
from .orm import GroupORM, MatchORM, TeamORM, group_teams


def team_schema(team: TeamORM) -> Team:
    return Team.model_validate(team)


def group_schema(group: GroupORM) -> Group:
    return Group(
        id=group.id,
        codigo_grupo=group.code,  # type: ignore[arg-type]
        name=group.name,
        team_ids=[equipo.id for equipo in group.teams],
    )


def group_detail_schema(group: GroupORM) -> GroupDetail:
    return GroupDetail(
        id=group.id,
        codigo_grupo=group.code,  # type: ignore[arg-type]
        name=group.name,
        team_ids=[equipo.id for equipo in group.teams],
        teams=[team_schema(equipo) for equipo in group.teams],
    )


def match_schema(match: MatchORM) -> Match:
    return Match.model_validate(match)


def get_team_or_404(db: Session, team_id: int) -> TeamORM:
    team = db.get(TeamORM, team_id)
    if team is None:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")
    return team


def get_group_or_404(db: Session, group_id: int) -> GroupORM:
    group = db.get(GroupORM, group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Grupo no encontrado")
    return group


def get_match_or_404(db: Session, match_id: int) -> MatchORM:
    match = db.get(MatchORM, match_id)
    if match is None:
        raise HTTPException(status_code=404, detail="Partido no encontrado")
    return match


def validate_country_code_available(db: Session, country_code: str, team_id: int | None = None) -> None:
    consulta = select(TeamORM.id).where(TeamORM.country_code == country_code)
    if team_id is not None:
        consulta = consulta.where(TeamORM.id != team_id)
    equipo_existente = db.scalar(consulta)
    if equipo_existente is not None:
        raise HTTPException(status_code=400, detail="El codigo de pais ya existe")


def validate_group_team_ids(db: Session, team_ids: list[int]) -> None:
    if len(team_ids) != 4:
        raise HTTPException(status_code=400, detail="Cada grupo debe tener exactamente 4 equipos")
    if len(set(team_ids)) != 4:
        raise HTTPException(status_code=400, detail="Los equipos dentro de un grupo deben ser unicos")

    ids_encontrados = set(db.scalars(select(TeamORM.id).where(TeamORM.id.in_(team_ids))).all())
    ids_faltantes = [team_id for team_id in team_ids if team_id not in ids_encontrados]
    if ids_faltantes:
        raise HTTPException(status_code=400, detail=f"Ids de equipo no encontrados: {ids_faltantes}")


def validate_group_code_available(db: Session, code: str, group_id: int | None = None) -> None:
    consulta = select(GroupORM.id).where(GroupORM.code == code)
    if group_id is not None:
        consulta = consulta.where(GroupORM.id != group_id)
    grupo_existente = db.scalar(consulta)
    if grupo_existente is not None:
        raise HTTPException(status_code=400, detail="El codigo de grupo ya existe")


def validate_teams_not_in_other_groups(db: Session, team_ids: list[int], group_id: int | None = None) -> None:
    consulta = select(group_teams.c.team_id, group_teams.c.group_id).where(group_teams.c.team_id.in_(team_ids))
    if group_id is not None:
        consulta = consulta.where(group_teams.c.group_id != group_id)
    filas_asignadas = db.execute(consulta).all()
    if filas_asignadas:
        ids_asignados = sorted({row.team_id for row in filas_asignadas})
        raise HTTPException(
            status_code=400,
            detail=f"Estos equipos ya pertenecen a otro grupo: {ids_asignados}",
        )


def validate_team_can_be_deleted(db: Session, team_id: int) -> None:
    fila_grupo = db.execute(select(group_teams.c.group_id).where(group_teams.c.team_id == team_id)).first()
    if fila_grupo is not None:
        raise HTTPException(status_code=400, detail="No se puede eliminar el equipo porque pertenece a un grupo")

    fila_partido = db.scalar(
        select(MatchORM.id).where((MatchORM.home_team_id == team_id) | (MatchORM.away_team_id == team_id))
    )
    if fila_partido is not None:
        raise HTTPException(status_code=400, detail="No se puede eliminar el equipo porque tiene partidos asociados")


def validar_partido_no_jugado(partido: MatchORM) -> None:
    if partido.home_score is not None or partido.away_score is not None:
        raise HTTPException(status_code=400, detail="El partido ya fue jugado")


def validate_group_can_be_deleted(db: Session, group_id: int) -> None:
    fila_partido = db.scalar(select(MatchORM.id).where(MatchORM.group_id == group_id))
    if fila_partido is not None:
        raise HTTPException(status_code=400, detail="No se puede eliminar el grupo porque tiene partidos asociados")


def validate_match_belongs_to_group(db: Session, group_id: int, home_team_id: int, away_team_id: int) -> None:
    group = get_group_or_404(db, group_id)
    ids_equipos_grupo = {equipo.id for equipo in group.teams}
    if home_team_id not in ids_equipos_grupo or away_team_id not in ids_equipos_grupo:
        raise HTTPException(status_code=400, detail="Ambos equipos deben pertenecer al grupo seleccionado")
    if home_team_id == away_team_id:
        raise HTTPException(status_code=400, detail="Un equipo no puede jugar contra si mismo")

    if existe_par_partido(db, group_id, home_team_id, away_team_id):
        raise HTTPException(status_code=400, detail="Ese partido ya existe en el grupo")


def build_group_schedule(group: GroupORM) -> list[tuple[int, int]]:
    ids_equipos = [equipo.id for equipo in group.teams]
    return list(combinations(ids_equipos, 2))


def simulate_score() -> tuple[int, int]:
    return random.randint(0, 4), random.randint(0, 4)


def pares_partidos_grupo(db: Session, group_id: int) -> set[tuple[int, int]]:
    partidos = db.scalars(select(MatchORM).where(MatchORM.group_id == group_id)).all()
    return {tuple(sorted((partido.home_team_id, partido.away_team_id))) for partido in partidos}


def existe_par_partido(db: Session, group_id: int, home_team_id: int, away_team_id: int) -> bool:
    pair = tuple(sorted((home_team_id, away_team_id)))
    return pair in pares_partidos_grupo(db, group_id)


def generate_group_matches(db: Session, group: GroupORM) -> list[MatchORM]:
    partidos_creados: list[MatchORM] = []
    pares_existentes = pares_partidos_grupo(db, group.id)

    for home_team_id, away_team_id in build_group_schedule(group):
        pair = tuple(sorted((home_team_id, away_team_id)))
        if pair in pares_existentes:
            continue
        partido = MatchORM(
            group_id=group.id,
            home_team_id=home_team_id,
            away_team_id=away_team_id,
            home_score=None,
            away_score=None,
            played_at=None,
        )
        db.add(partido)
        db.flush()
        partidos_creados.append(partido)

    return partidos_creados


def simulate_match(db: Session, match: MatchORM) -> MatchORM:
    if match.home_score is not None and match.away_score is not None:
        return match

    goles_local, goles_visitante = simulate_score()
    match.home_score = goles_local
    match.away_score = goles_visitante
    match.played_at = datetime.now(timezone.utc)
    db.add(match)
    db.flush()
    return match


def simulate_group_phase(db: Session) -> tuple[int, int]:
    partidos_simulados = 0
    grupos_actualizados = 0
    grupos = db.scalars(select(GroupORM).order_by(GroupORM.id)).all()

    for grupo in grupos:
        grupo_simulado = False
        partidos_creados = generate_group_matches(db, grupo)
        if partidos_creados:
            grupo_simulado = True

        partidos = db.scalars(select(MatchORM).where(MatchORM.group_id == grupo.id)).all()
        for partido in partidos:
            if partido.home_score is None or partido.away_score is None:
                simulate_match(db, partido)
                partidos_simulados += 1
                grupo_simulado = True

        if grupo_simulado:
            grupos_actualizados += 1

    db.commit()
    return partidos_simulados, grupos_actualizados


def team_name(db: Session, team_id: int) -> str:
    return get_team_or_404(db, team_id).name


def compute_group_standings(db: Session, group_id: int) -> list[StandingRow]:
    group = get_group_or_404(db, group_id)
    estadisticas: dict[int, dict[str, int]] = defaultdict(lambda: {
        "played": 0,
        "wins": 0,
        "draws": 0,
        "losses": 0,
        "goals_for": 0,
        "goals_against": 0,
        "points": 0,
    })

    for equipo in group.teams:
        estadisticas[equipo.id]

    partidos = db.scalars(select(MatchORM).where(MatchORM.group_id == group.id)).all()
    for partido in partidos:
        if partido.home_score is None or partido.away_score is None:
            continue

        local = estadisticas[partido.home_team_id]
        visitante = estadisticas[partido.away_team_id]
        local["played"] += 1
        visitante["played"] += 1
        local["goals_for"] += partido.home_score
        local["goals_against"] += partido.away_score
        visitante["goals_for"] += partido.away_score
        visitante["goals_against"] += partido.home_score

        if partido.home_score > partido.away_score:
            local["wins"] += 1
            local["points"] += 3
            visitante["losses"] += 1
        elif partido.home_score < partido.away_score:
            visitante["wins"] += 1
            visitante["points"] += 3
            local["losses"] += 1
        else:
            local["draws"] += 1
            visitante["draws"] += 1
            local["points"] += 1
            visitante["points"] += 1

    filas = [
        StandingRow(
            team_id=team_id,
            team_name=team_name(db, team_id),
            group_id=group.id,
            codigo_grupo=group.code,
            position=0,
            played=team_stats["played"],
            wins=team_stats["wins"],
            draws=team_stats["draws"],
            losses=team_stats["losses"],
            goals_for=team_stats["goals_for"],
            goals_against=team_stats["goals_against"],
            gd=team_stats["goals_for"] - team_stats["goals_against"],
            points=team_stats["points"],
        )
        for team_id, team_stats in estadisticas.items()
    ]

    filas.sort(
        key=lambda fila: (
            -fila.points,
            -fila.goal_difference,
            -fila.goals_for,
            fila.team_name.lower(),
        ),
    )

    for index, fila in enumerate(filas, start=1):
        filas[index - 1] = fila.model_copy(update={"position": index})

    return filas


def compute_all_standings(db: Session) -> list[StandingRow]:
    todas_las_filas: list[StandingRow] = []
    grupos = db.scalars(select(GroupORM).order_by(GroupORM.id)).all()
    for grupo in grupos:
        todas_las_filas.extend(compute_group_standings(db, grupo.id))
    return todas_las_filas


def compute_qualified_teams(db: Session) -> ClassificationResult:
    primeros_lugares: list[QualifiedTeam] = []
    segundos_lugares: list[QualifiedTeam] = []
    terceros: list[StandingRow] = []

    grupos = db.scalars(select(GroupORM).order_by(GroupORM.id)).all()
    for grupo in grupos:
        posiciones = compute_group_standings(db, grupo.id)
        if not posiciones:
            continue
        primeros_lugares.append(QualifiedTeam(row=posiciones[0], category="primer_lugar"))
        if len(posiciones) > 1:
            segundos_lugares.append(QualifiedTeam(row=posiciones[1], category="segundo_lugar"))
        if len(posiciones) > 2:
            terceros.append(posiciones[2])

    terceros.sort(
        key=lambda fila: (
            -fila.points,
            -fila.goal_difference,
            -fila.goals_for,
            fila.team_name.lower(),
        ),
    )
    mejores_terceros = [QualifiedTeam(row=fila, category="mejor_tercero") for fila in terceros[:8]]

    return ClassificationResult(
        primeros_lugares=primeros_lugares,
        segundos_lugares=segundos_lugares,
        mejores_terceros=mejores_terceros,
        qualified_teams=primeros_lugares + segundos_lugares + mejores_terceros,
    )


def clear_competition_data(db: Session) -> None:
    db.execute(delete(MatchORM))
    db.execute(delete(group_teams))
    db.execute(delete(GroupORM))
    db.commit()
