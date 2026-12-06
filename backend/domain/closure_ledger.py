"""Record immutable window decisions and suspend earlier release after a positive visit."""
from datetime import timedelta

from fastapi import HTTPException
from psycopg.types.json import Jsonb

from domain.assess_jobs import approved_input
from domain.estate import neighborhood
from domain.work_policy import PROTECTION_CUTOFF, ensure_exclusive, reasons
from domain.work_requests import find


def _record(conn, work_id, action, reason, note, actor_id, snapshot, assessment_id=None):
    state = "deferred" if action in {"deferred", "suspended"} else action
    conn.execute("UPDATE facade_work_requests SET state=%s WHERE id=%s", (state, work_id))
    return conn.execute(
        """INSERT INTO exterior_window_ledger
        (work_id, assessment_id, action, reason, record_ref, recorded_by, policy_snapshot)
        VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING *""",
        (work_id, assessment_id, action, reason, note, actor_id, Jsonb(snapshot)),
    ).fetchone()


def sign(conn, work_id, actor_id, decision):
    work = find(conn, work_id, lock=True)
    if work["state"] not in {"planned", "deferred"}:
        raise HTTPException(409, "已放行或已完成的维护窗不能再签批")
    assessment = approved_input(conn, work, decision.assessment_id)
    previous = conn.execute(
        """SELECT * FROM exterior_window_ledger WHERE work_id=%s AND assessment_id=%s
        AND action='deferred' ORDER BY id DESC LIMIT 1""", (work_id, decision.assessment_id),
    ).fetchone()
    if previous:
        return previous
    blocks = reasons(assessment, work["activity"])
    if not blocks:
        ensure_exclusive(conn, work)
    action = "deferred" if blocks else "released"
    snapshot = {
        "review": assessment, "cutoff": PROTECTION_CUTOFF, "activity": work["activity"], "blocks": blocks,
    }
    return _record(
        conn, work_id, action, blocks[0]["reason"] if blocks else "conditions_met",
        decision.record_ref, actor_id, snapshot, decision.assessment_id,
    )


def suspend_for_detection(conn, area, actor_id, visit):
    affected = neighborhood(conn, area["id"])
    through = visit["visit_on"] + timedelta(days=area["buffer_days"])
    rows = conn.execute(
        """SELECT id FROM facade_work_requests WHERE state='released' AND zone_id=ANY(%s)
        AND (zone_id=%s OR activity<>'quiet_visual') AND start_on<=%s AND end_on>=%s
        ORDER BY id FOR UPDATE""",
        ([row["id"] for row in affected], area["id"], through, visit["visit_on"]),
    ).fetchall()
    for row in rows:
        _record(
            conn, row["id"], "suspended", "new_confirmed_nest", visit["evidence_ref"], actor_id,
            {"visit_id": visit["id"], "zone_code": area["zone_code"], "buffer_end": through.isoformat()},
        )
    return [row["id"] for row in rows]


def finish(conn, work_id, actor_id, completion):
    work = find(conn, work_id, lock=True)
    if work["state"] != "released":
        raise HTTPException(409, "只有当前放行的窗口可登记收工")
    if not work["start_on"] <= completion.finished_on <= work["end_on"]:
        raise HTTPException(409, "收工日期不在放行窗口内")
    return _record(
        conn, work_id, "completed", "handoff_received", completion.record_ref, actor_id,
        {"finished_on": completion.finished_on.isoformat()},
    )


def history(conn, work_id):
    find(conn, work_id)
    return conn.execute(
        """SELECT id, assessment_id, action, reason, record_ref, policy_snapshot, recorded_at
        FROM exterior_window_ledger WHERE work_id=%s ORDER BY id""", (work_id,),
    ).fetchall()
