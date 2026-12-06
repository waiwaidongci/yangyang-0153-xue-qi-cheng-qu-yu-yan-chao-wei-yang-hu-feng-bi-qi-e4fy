"""Keep weather-limited visits out of the detection likelihood."""
from datetime import timedelta

EVIDENCE_LOOKBACK_DAYS = 21
FRESHNESS_DAYS = 7


def zone_evidence(readings, work, buffer_days):
    assessments = [
        row for row in readings
        if row["visit_on"] < work["start_on"] and row["observation"] != "obscured"
    ]
    independent_days = {row["visit_on"] for row in assessments}
    recent = max(independent_days, default=None)
    hits = [
        row for row in readings
        if row["observation"] == "detected"
        and row["visit_on"] >= work["start_on"] - timedelta(days=buffer_days)
    ]
    return {
        "qualifying_days": len(independent_days),
        "observer_count": len({row["observer_code"] for row in assessments}),
        "last_qualifying_visit": recent.isoformat() if recent else None,
        "fresh": recent is not None and (work["start_on"] - recent).days <= FRESHNESS_DAYS,
        "recent_detections": [row["id"] for row in hits],
        "clear_days": len({row["visit_on"] for row in assessments if row["observation"] == "clear"}),
        "positive_days": len({row["visit_on"] for row in assessments if row["observation"] == "detected"}),
        "excluded_obscured": sum(row["observation"] == "obscured" for row in readings),
    }
