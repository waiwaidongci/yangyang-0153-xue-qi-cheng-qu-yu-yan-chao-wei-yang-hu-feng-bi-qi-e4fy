from fastapi import HTTPException

from domain.estate import zone


def register(conn, actor_id, request):
    area = zone(conn, request.zone_id, lock=True)
    if request.start_on < area["opens_on"] or request.end_on > area["closes_on"]:
        raise HTTPException(409, "该维护窗超出当前观测季的管理时段")
    return conn.execute(
        """INSERT INTO facade_work_requests (zone_id, reference, activity, start_on, end_on, plan_ref, requested_by)
        VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING *""",
        (request.zone_id, request.reference, request.activity, request.start_on, request.end_on,
         request.plan_ref, actor_id),
    ).fetchone()


def find(conn, work_id, lock=False):
    row = conn.execute("SELECT * FROM facade_work_requests WHERE id=%s", (work_id,)).fetchone()
    if not row:
        raise HTTPException(404, "未找到该维护申请")
    if lock:
        zone(conn, row["zone_id"], lock=True)
        row = conn.execute(
            "SELECT * FROM facade_work_requests WHERE id=%s FOR UPDATE", (work_id,),
        ).fetchone()
    return row


def recent(conn):
    return conn.execute(
        """SELECT w.id, w.reference, w.activity, w.start_on, w.end_on, w.state, z.zone_code
        FROM facade_work_requests w JOIN facade_zones z ON z.id=w.zone_id
        ORDER BY w.start_on DESC, w.id DESC LIMIT 150"""
    ).fetchall()
