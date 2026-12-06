from fastapi import APIRouter, Depends

from domain.assess_jobs import request_calculation
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(prefix="/maintenance", tags=["重复调查占用推断"])


@router.post("/{work_id}/occupancy", status_code=202)
def compute(work_id: int, actor=Depends(require("operator", "reviewer"))):
    with transaction() as conn:
        return request_calculation(conn, work_id)
