from domain.survey_fixtures import historic_trials, initial_visits


def seed(conn):
    conn.execute(
        """INSERT INTO nest_seasons (reference,district,opens_on,closes_on,buffer_days)
        VALUES ('SWIFT-SIM-26','西临区院落立面','2026-05-01','2026-08-31',10)
        ON CONFLICT (reference) DO NOTHING"""
    )
    season_id = conn.execute(
        "SELECT id FROM nest_seasons WHERE reference='SWIFT-SIM-26'",
    ).fetchone()["id"]
    operator_id = conn.execute("SELECT id FROM app_users WHERE email='operator@demo.local'").fetchone()["id"]
    with conn.cursor() as cursor:
        cursor.executemany(
            """INSERT INTO facade_zones (season_id,zone_code,label,exposure)
            VALUES (%s,%s,%s,%s) ON CONFLICT (season_id,zone_code) DO NOTHING""",
            [
                (season_id, "COURT", "院落观察面", "open"),
                (season_id, "NORTH", "北连廊", "sheltered"),
                (season_id, "SOUTH", "南连廊", "sheltered"),
                (season_id, "TOWER", "独立钟楼立面", "open"),
            ],
        )
        zones = {
            row["zone_code"]: row["id"] for row in conn.execute(
                "SELECT zone_code,id FROM facade_zones WHERE season_id=%s", (season_id,),
            ).fetchall()
        }
        cursor.executemany(
            """INSERT INTO facade_adjacency (season_id,zone_low,zone_high)
            VALUES (%s,%s,%s) ON CONFLICT (zone_low,zone_high) DO NOTHING""",
            [(season_id, *sorted((zones["COURT"], zones[code]))) for code in ("NORTH", "SOUTH")],
        )
        cursor.executemany(
            """INSERT INTO historic_detection_visits (exposure,history_site,repeat_no,detected)
            VALUES (%s,%s,%s,%s) ON CONFLICT (exposure,history_site,repeat_no) DO NOTHING""",
            historic_trials(),
        )
        cursor.executemany(
            """INSERT INTO exterior_visits
            (zone_id,visit_on,observation,minutes,observer_code,evidence_ref,entered_by)
            VALUES (%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING""",
            [(zones[code], date, observation, minutes, observer, ref, operator_id)
             for code, date, observation, minutes, observer, ref in initial_visits()],
        )
