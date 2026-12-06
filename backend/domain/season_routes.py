from fastapi import APIRouter, Depends

from domain import estate
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(prefix="/nest-seasons", tags=["观测季和养护立面"])


@router.get("")
def list_seasons(actor=Depends(require())):
    with transaction() as conn:
        return estate.seasons(conn)


@router.get("/{season_id}/zones")
def list_zones(season_id: int, actor=Depends(require())):
    with transaction() as conn:
        return estate.zones(conn, season_id)
