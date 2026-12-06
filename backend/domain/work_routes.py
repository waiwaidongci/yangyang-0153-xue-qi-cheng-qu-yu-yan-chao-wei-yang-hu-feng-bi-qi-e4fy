from fastapi import APIRouter, Depends

from domain import work_requests
from domain.forms import WorkRequest
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(prefix="/maintenance", tags=["养护范围申请"])


@router.get("")
def list_work(actor=Depends(require())):
    with transaction() as conn:
        return work_requests.recent(conn)


@router.post("", status_code=201)
def create(request: WorkRequest, actor=Depends(require("operator"))):
    with transaction() as conn:
        return work_requests.register(conn, actor["id"], request)
