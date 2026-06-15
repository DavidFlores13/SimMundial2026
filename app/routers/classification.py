from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import ClassificationResult
from ..services import compute_qualified_teams

router = APIRouter(prefix="/classification", tags=["classification"])


@router.get("/qualified", response_model=ClassificationResult)
def get_qualified_teams(db: Session = Depends(get_db)) -> ClassificationResult:
    return compute_qualified_teams(db)
