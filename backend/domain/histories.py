"""Build deterministic and auditable visit histories for the work-window footprint."""
from collections import defaultdict
from datetime import timedelta
from hashlib import sha256
import json

from domain.estate import neighborhood
from domain.survey_gate import EVIDENCE_LOOKBACK_DAYS


def site_trials(conn):
    histories = defaultdict(list)
    rows = conn.execute(
        """SELECT exposure, history_site, detected FROM historic_detection_visits
        ORDER BY exposure, history_site, repeat_no"""
    ).fetchall()
    for row in rows:
        histories[row["exposure"], row["history_site"]].append(row["detected"])
    grouped = defaultdict(list)
    for (exposure, _), repeats in histories.items():
        grouped[exposure].append(repeats)
    return grouped


def window_visits(conn, work, season):
    zones = neighborhood(conn, work["zone_id"])
    first = work["start_on"] - timedelta(days=max(EVIDENCE_LOOKBACK_DAYS, season["buffer_days"]))
    visits = conn.execute(
        """SELECT id, zone_id, visit_on, observation, observer_code, minutes
        FROM exterior_visits WHERE zone_id=ANY(%s) AND visit_on BETWEEN %s AND %s
        ORDER BY zone_id, visit_on, id""",
        ([row["id"] for row in zones], first, work["end_on"]),
    ).fetchall()
    grouped = {row["id"]: [] for row in zones}
    for visit in visits:
        grouped[visit["zone_id"]].append(visit)
    return zones, grouped


def fingerprint(work, season, zones, grouped, training):
    content = json.dumps(
        [work["id"], work["start_on"], work["end_on"], season["buffer_days"], zones, grouped, training],
        sort_keys=True, default=str, separators=(",", ":"),
    )
    return sha256(content.encode()).hexdigest()
