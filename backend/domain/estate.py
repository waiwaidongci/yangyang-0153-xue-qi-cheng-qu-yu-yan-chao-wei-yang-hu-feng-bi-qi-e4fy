from fastapi import HTTPException


def seasons(conn):
    return conn.execute("SELECT * FROM nest_seasons ORDER BY opens_on, id").fetchall()


def zones(conn, season_id):
    if not conn.execute("SELECT 1 FROM nest_seasons WHERE id=%s", (season_id,)).fetchone():
        raise HTTPException(404, "未找到该观测季")
    return conn.execute(
        "SELECT id, zone_code, label, exposure FROM facade_zones WHERE season_id=%s ORDER BY zone_code",
        (season_id,),
    ).fetchall()


def zone(conn, zone_id, lock=False):
    row = conn.execute(
        """SELECT z.*, s.opens_on, s.closes_on, s.buffer_days
        FROM facade_zones z JOIN nest_seasons s ON s.id=z.season_id WHERE z.id=%s"""
        + (" FOR UPDATE OF s" if lock else ""), (zone_id,),
    ).fetchone()
    if not row:
        raise HTTPException(404, "未找到该立面观测区")
    return row


def neighborhood(conn, zone_id):
    return conn.execute(
        """SELECT id, zone_code, exposure FROM facade_zones
        WHERE id=%s OR id IN (
            SELECT CASE WHEN zone_low=%s THEN zone_high ELSE zone_low END
            FROM facade_adjacency WHERE zone_low=%s OR zone_high=%s
        ) ORDER BY id""", (zone_id, zone_id, zone_id, zone_id),
    ).fetchall()
