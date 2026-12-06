from fastapi import APIRouter, Depends

from domain import closure_ledger
from domain.forms import Completion, WindowDecision
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(prefix="/maintenance", tags=["保护封闭及放行记录"])


@router.post("/{work_id}/window-review", status_code=201)
def decision(work_id: int, review: WindowDecision, actor=Depends(require("reviewer"))):
    with transaction() as conn:
        return closure_ledger.sign(conn, work_id, actor["id"], review)


@router.post("/{work_id}/finish", status_code=201)
def finish(work_id: int, completion: Completion, actor=Depends(require("operator"))):
    with transaction() as conn:
        return closure_ledger.finish(conn, work_id, actor["id"], completion)


@router.get("/{work_id}/window-ledger")
def ledger(work_id: int, actor=Depends(require())):
    with transaction() as conn:
        return closure_ledger.history(conn, work_id)
