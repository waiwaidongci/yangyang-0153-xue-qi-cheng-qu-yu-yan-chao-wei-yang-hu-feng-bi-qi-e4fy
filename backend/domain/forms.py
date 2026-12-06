from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, model_validator

Reference = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=90)]
Observation = Literal["detected", "clear", "obscured"]
Activity = Literal["quiet_visual", "access_platform", "surface_repair"]
WorkState = Literal["planned", "deferred", "released", "completed"]


class Visit(BaseModel):
    visited_on: date
    observation: Observation
    minutes: int = Field(ge=5, le=90)
    observer_code: Reference
    evidence_ref: Reference


class WorkRequest(BaseModel):
    zone_id: int = Field(gt=0)
    reference: Reference
    activity: Activity
    start_on: date
    end_on: date
    plan_ref: Reference

    @model_validator(mode="after")
    def ordered_range(self):
        if not 0 <= (self.end_on - self.start_on).days <= 14:
            raise ValueError("养护区间应为一至十五个连续日")
        return self


class WindowDecision(BaseModel):
    assessment_id: int = Field(gt=0)
    record_ref: Reference


class Completion(BaseModel):
    record_ref: Reference
    finished_on: date
