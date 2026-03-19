import os
import sys
from datetime import date, datetime
from decimal import Decimal

from flask import Blueprint, request, jsonify

from app.database import get_connection

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
mark_trend_bp = Blueprint('mark_trend', __name__)


def _row_to_json(row):
    def v(x):
        if isinstance(x, datetime):
            return x.strftime("%Y-%m-%d %H:%M:%S")
        if isinstance(x, date):
            return x.isoformat()
        if isinstance(x, Decimal):
            return float(x)
        if isinstance(x, (bytes, bytearray)):
            return x.decode(errors="replace")
        return x

    return {k: v(val) for k, val in row.items()}


@mark_trend_bp.route('/market/trend_list', methods=['POST'])
def get_mark_trend():
    d = request.get_json(silent=True) or {}
    page = max(1, int(d.get('page') or 1))
    page_size = min(100, max(1, int(d.get('page_size') or 10)))
    start_time = (d.get('start_time') or '').strip()
    end_time = (d.get('end_time') or '').strip()
    off = (page - 1) * page_size

    where, params = ["1=1"], []
    if start_time:
        where.append("create_time >= %s")
        params.append(start_time)
    if end_time:
        where.append("create_time <= %s")
        params.append(end_time)
    w = " AND ".join(where)

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(*) AS c FROM mark_trend WHERE {w}", params)
            total = cur.fetchone()["c"]
            cur.execute(
                f"SELECT * FROM mark_trend WHERE {w} ORDER BY id ASC LIMIT %s OFFSET %s",
                params + [page_size, off],
            )
            rows = [_row_to_json(r) for r in cur.fetchall()]
        return jsonify(
            code=200, msg="success", data=rows, total=total, page=page, page_size=page_size
        )
    except Exception as e:
        return jsonify(code=500, msg=str(e), data=[]), 500
    finally:
        if conn:
            conn.close()

@mark_trend_bp.route('/market/trend_add', methods=['POST'])
def add_mark_trend():
    data = request.get_json(silent=True) or {}
    conn = None
    try:
        conn = get_connection()
        insert_sql = "INSERT INTO mark_trend (create_time, category, trend,rate) VALUES (%s, %s, %s, %s)"
        with conn.cursor() as cur:
            cur.execute(insert_sql, (data['create_time'], data['category'], data['trend'],data['rate']))
            conn.commit()
            return jsonify(code=200, msg="success", data=data)
    except Exception as e:
        return jsonify(code=500, msg=str(e), data=[]), 500
    finally:
        if conn:
            conn.close()
@mark_trend_bp.route('/market/trend_update', methods=['POST'])
def update_mark_trend():
    data = request.get_json(silent=True) or {}
    conn = None
    try:
        conn = get_connection()
        update_sql= "UPDATE mark_trend SET create_time = %s, category = %s, trend = %s, rate = %s WHERE id = %s"
        with conn.cursor() as cur:
            cur.execute(update_sql,(data['create_time'], data['category'], data['trend'],data['rate'], data['id']))
            conn.commit()
            return jsonify(code=200, msg="success", data=data)
    except Exception as e:
        return jsonify(code=500, msg=str(e), data=[]), 500
    finally:
        if conn:
            conn.close()
@mark_trend_bp.route('/market/trend_delete', methods=['POST'])
def delete_mark_trend():
    data = request.get_json(silent = True) or {}
    conn = None
    try:
        conn = get_connection()
        delete_sql = "DELETE FROM mark_trend WHERE id in (%s)"
        with conn.cursor() as cur:
            cur.execute(delete_sql, (data['id'],))
            conn.commit()
            return jsonify(code=200, msg="success", data=data)
    except Exception as e:
        return jsonify(code=500, msg=str(e), data=[]), 500
    finally:
        if conn:
            conn.close()