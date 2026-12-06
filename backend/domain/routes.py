from fastapi import APIRouter

from domain import assessment_routes, closure_routes, season_routes, survey_routes, work_routes

router = APIRouter()
for group in (season_routes, survey_routes, work_routes, assessment_routes, closure_routes):
    router.include_router(group.router)
