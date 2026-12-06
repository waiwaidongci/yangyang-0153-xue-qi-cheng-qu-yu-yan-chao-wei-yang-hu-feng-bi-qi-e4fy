from fastapi import HTTPException

PROTECTION_CUTOFF = 0.35


def reasons(result, activity):
    assessed = result["zones"] if activity != "quiet_visual" else [
        area for area in result["zones"] if area["in_scope"]
    ]
    blocked = []
    for area in assessed:
        code = area["zone_code"]
        if area["recent_detections"]:
            blocked.append({"zone_code": code, "reason": "confirmed_nest_buffer"})
        elif not area["fresh"] or area["qualifying_days"] < 3 or area["observer_count"] < 2:
            blocked.append({"zone_code": code, "reason": "insufficient_independent_surveys"})
        elif area["occupancy_probability"] >= PROTECTION_CUTOFF:
            blocked.append({"zone_code": code, "reason": "estimated_occupancy"})
    return blocked


def ensure_exclusive(conn, work):
    overlap = conn.execute(
        """SELECT id, reference FROM facade_work_requests
        WHERE id<>%s AND zone_id=%s AND state='released' AND start_on<=%s AND end_on>=%s
        ORDER BY id LIMIT 1""", (work["id"], work["zone_id"], work["end_on"], work["start_on"]),
    ).fetchone()
    if overlap:
        raise HTTPException(409, {"reason": "active_window_overlap", "reference": overlap["reference"]})
