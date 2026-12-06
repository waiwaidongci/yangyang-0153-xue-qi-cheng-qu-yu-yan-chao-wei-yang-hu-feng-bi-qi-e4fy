from fastapi import APIRouter, Depends

from domain import visits
from domain.forms import Visit
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(prefix="/facade-zones/{zone_id}/exterior-visits", tags=["非接触重复观测"])


@router.get("")
def list_visits(zone_id: int, actor=Depends(require("operator", "reviewer"))):
    with transaction() as conn:
        return visits.list_visits(conn, zone_id)


@router.post("", status_code=201)
def record_visit(zone_id: int, visit: Visit, actor=Depends(require("operator"))):
    with transaction() as conn:
        return visits.submit(conn, zone_id, actor["id"], visit)
