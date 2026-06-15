from fastapi import APIRouter, Depends
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Match, MatchCreate, MatchUpdate
from ..orm import MatchORM
from ..services import match_schema, get_match_or_404, validate_match_belongs_to_group

router = APIRouter(prefix="/matches", tags=["matches"])


@router.post("/", response_model=Match, status_code=201)
def create_match(payload: MatchCreate, db: Session = Depends(get_db)) -> Match:
    validate_match_belongs_to_group(db, payload.group_id, payload.home_team_id, payload.away_team_id)
    match = MatchORM(**payload.model_dump())
    db.add(match)
    db.commit()
    db.refresh(match)
    return match_schema(match)


@router.get("/", response_model=list[Match])
def list_matches(db: Session = Depends(get_db)) -> list[Match]:
    matches = db.scalars(select(MatchORM).order_by(MatchORM.id)).all()
    return [match_schema(match) for match in matches]


@router.get("/{match_id}", response_model=Match)
def get_match(match_id: int, db: Session = Depends(get_db)) -> Match:
    return match_schema(get_match_or_404(db, match_id))


@router.put("/{match_id}", response_model=Match)
def update_match(match_id: int, payload: MatchUpdate, db: Session = Depends(get_db)) -> Match:
    match = get_match_or_404(db, match_id)
    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(match, key, value)
    db.commit()
    db.refresh(match)
    return match_schema(match)


@router.delete("/{match_id}", status_code=204)
def delete_match(match_id: int, db: Session = Depends(get_db)) -> None:
    get_match_or_404(db, match_id)
    db.execute(delete(MatchORM).where(MatchORM.id == match_id))
    db.commit()
