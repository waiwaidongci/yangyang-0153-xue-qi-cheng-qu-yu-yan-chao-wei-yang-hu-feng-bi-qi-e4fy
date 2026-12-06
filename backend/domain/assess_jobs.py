from fastapi import HTTPException
from psycopg.types.json import Jsonb

from domain import histories, occupancy
from domain.estate import zone
from domain.survey_gate import zone_evidence
from domain.work_requests import find
from foundation.jobs import enqueue


def current_snapshot(conn, work):
    season = zone(conn, work["zone_id"])
    zones, visits = histories.window_visits(conn, work, season)
    trials = histories.site_trials(conn)
    digest = histories.fingerprint(work, season, zones, visits, trials)
    return season, zones, visits, trials, digest


def request_calculation(conn, work_id):
    work = find(conn, work_id, lock=True)
    if work["state"] not in {"planned", "deferred"}:
        raise HTTPException(409, "只有计划中或保护性推迟的工单可以计算")
    *_, snapshot = current_snapshot(conn, work)
    existing = conn.execute(
        """SELECT a.id AS assessment_id, a.job_id FROM occupancy_assessments a
        JOIN worker_jobs j ON j.id=a.job_id WHERE a.work_id=%s AND a.snapshot_sha=%s
        AND j.status IN ('queued','completed') ORDER BY a.id DESC LIMIT 1""", (work_id, snapshot),
    ).fetchone()
    if existing:
        return existing
    job_id = enqueue(conn, "repeat_visit_occupancy", {"work_id": work_id, "snapshot_sha": snapshot})
    return conn.execute(
        """INSERT INTO occupancy_assessments (work_id, job_id, snapshot_sha) VALUES (%s,%s,%s)
        RETURNING id AS assessment_id, job_id""", (work_id, job_id, snapshot),
    ).fetchone()


def calculate(conn, payload):
    work = find(conn, payload["work_id"], lock=True)
    season, zones, visits, trials, snapshot = current_snapshot(conn, work)
    if payload["snapshot_sha"] != snapshot:
        raise ValueError("巡查记录在任务启动前发生变更，请基于当前证据重新排队")
    row = conn.execute(
        """SELECT a.id FROM occupancy_assessments a JOIN worker_jobs j ON j.id=a.job_id
        WHERE a.work_id=%s AND a.snapshot_sha=%s AND j.status='queued' AND a.output IS NULL
        ORDER BY a.id LIMIT 1""", (work["id"], snapshot),
    ).fetchone()
    if not row:
        raise ValueError("巡查记录在任务启动前发生变更，请基于当前证据重新排队")
    models = {name: occupancy.fit(samples) for name, samples in trials.items()}
    assessments = []
    for area in zones:
        evidence = zone_evidence(visits[area["id"]], work, season["buffer_days"])
        parameters = models[area["exposure"]]
        if evidence["recent_detections"] or evidence["positive_days"]:
            probability = 1.0
        else:
            probability = occupancy.posterior_after_misses(
                parameters["prior_occupancy"], parameters["per_visit_detection"], evidence["clear_days"],
            )
        assessments.append({
            **area, **evidence, "occupancy_probability": round(probability, 8),
            "in_scope": area["id"] == work["zone_id"],
        })
    result = {
        "assessment_id": row["id"], "reference": work["reference"], "buffer_days": season["buffer_days"],
        "models": models, "zones": assessments, "snapshot_sha": snapshot,
    }
    conn.execute(
        "UPDATE occupancy_assessments SET output=%s, calculated_at=now() WHERE id=%s", (Jsonb(result), row["id"]),
    )
    return result


def approved_input(conn, work, assessment_id):
    row = conn.execute(
        """SELECT snapshot_sha, output FROM occupancy_assessments
        WHERE id=%s AND work_id=%s AND output IS NOT NULL""", (assessment_id, work["id"]),
    ).fetchone()
    if not row:
        raise HTTPException(409, {"reason": "assessment_missing", "assessment_id": assessment_id})
    *_, snapshot = current_snapshot(conn, work)
    if row["snapshot_sha"] != snapshot:
        raise HTTPException(409, {"reason": "stale_survey_snapshot", "assessment_id": assessment_id})
    return row["output"]
