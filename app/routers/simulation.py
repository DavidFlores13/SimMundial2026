from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import SimulationResult
from ..services import simulate_group_phase

router = APIRouter(prefix="/simulation", tags=["simulation"])


@router.post("/groups", response_model=SimulationResult)
def simulate_groups(db: Session = Depends(get_db)) -> SimulationResult:
    simulated, groups_updated = simulate_group_phase(db)
    return SimulationResult(simulated_matches=simulated, groups_updated=groups_updated)
