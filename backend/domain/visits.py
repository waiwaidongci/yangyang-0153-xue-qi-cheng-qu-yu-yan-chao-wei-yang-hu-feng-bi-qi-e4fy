from fastapi import HTTPException

from domain.closure_ledger import suspend_for_detection
from domain.estate import zone


def list_visits(conn, zone_id):
    zone(conn, zone_id)
    return conn.execute(
        """SELECT id, visit_on, observation, minutes, observer_code, evidence_ref
        FROM exterior_visits WHERE zone_id=%s ORDER BY visit_on DESC, id DESC LIMIT 100""",
        (zone_id,),
    ).fetchall()


def submit(conn, zone_id, actor_id, visit):
    area = zone(conn, zone_id, lock=True)
    if not area["opens_on"] <= visit.visited_on <= area["closes_on"]:
        raise HTTPException(409, "巡查日期不在这个观测季内")
    if visit.observation != "obscured" and visit.minutes < 15:
        raise HTTPException(409, {"reason": "insufficient_watch", "minimum_minutes": 15})
    row = conn.execute(
        """INSERT INTO exterior_visits (zone_id, visit_on, observation, minutes, observer_code, evidence_ref, entered_by)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
        RETURNING id, zone_id, visit_on, observation, minutes, observer_code, evidence_ref""",
        (zone_id, visit.visited_on, visit.observation, visit.minutes, visit.observer_code, visit.evidence_ref, actor_id),
    ).fetchone()
    if row["observation"] == "detected":
        row["suspended_work"] = suspend_for_detection(conn, area, actor_id, row)
    return row
