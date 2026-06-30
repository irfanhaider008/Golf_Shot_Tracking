"""Shot CRUD and query operations.

All user-supplied values are passed as parameterized query arguments (?).
Column names and ORDER BY clauses come from a fixed whitelist / project config only.
"""

from math import ceil

from flask import current_app

from app.config_loader import field_columns
from app.database import db_cursor
from app.models.shot import Shot

_SORT_MAP = {
    "shot_datetime_desc": "shot_datetime DESC",
    "shot_datetime_asc": "shot_datetime ASC",
    "distance_desc": "distance DESC",
    "distance_asc": "distance ASC",
    "club_asc": "club ASC",
}


def _cols():
    return field_columns(current_app.config["PROJECT"])


def create_shot(data):
    cols = _cols()
    with db_cursor() as cur:
        cur.execute(
            f"""
            INSERT INTO shots (
                {cols['shot_datetime']}, {cols['club']}, {cols['distance']},
                {cols['deviation']}, {cols['surface']}, {cols['ball_type']},
                {cols['notes']}
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["shot_datetime"],
                data["club"],
                data["distance"],
                data.get("deviation"),
                data.get("surface"),
                data.get("ball_type"),
                data.get("notes"),
            ),
        )
        return cur.lastrowid


def update_shot(shot_id, data):
    cols = _cols()
    with db_cursor() as cur:
        cur.execute(
            f"""
            UPDATE shots SET
                {cols['shot_datetime']} = ?,
                {cols['club']} = ?,
                {cols['distance']} = ?,
                {cols['deviation']} = ?,
                {cols['surface']} = ?,
                {cols['ball_type']} = ?,
                {cols['notes']} = ?,
                updated_at = datetime('now')
            WHERE id = ?
            """,
            (
                data["shot_datetime"],
                data["club"],
                data["distance"],
                data.get("deviation"),
                data.get("surface"),
                data.get("ball_type"),
                data.get("notes"),
                shot_id,
            ),
        )
        return cur.rowcount > 0


def delete_shot(shot_id):
    with db_cursor() as cur:
        cur.execute("DELETE FROM shots WHERE id = ?", (shot_id,))
        return cur.rowcount > 0


def get_shot_by_id(shot_id):
    with db_cursor() as cur:
        cur.execute("SELECT * FROM shots WHERE id = ?", (shot_id,))
        row = cur.fetchone()
        return Shot.from_row(row) if row else None


def _build_filters(club=None, search=None):
    clauses = []
    params = []
    cols = _cols()

    if club:
        clauses.append(f"{cols['club']} = ?")
        params.append(club)

    if search:
        clauses.append(f"LOWER({cols['notes']}) LIKE ?")
        params.append(f"%{search.lower()}%")

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return where, params


def get_shots(club=None, search=None, sort="shot_datetime_desc", page=1, per_page=None):
    cfg = current_app.config["PROJECT"]
    per_page = per_page or cfg["pagination"]["per_page"]
    order = _SORT_MAP.get(sort, _SORT_MAP["shot_datetime_desc"])
    where, params = _build_filters(club, search)
    offset = (page - 1) * per_page

    with db_cursor() as cur:
        cur.execute(f"SELECT COUNT(*) FROM shots {where}", params)
        total = cur.fetchone()[0]

        cur.execute(
            f"SELECT * FROM shots {where} ORDER BY {order} LIMIT ? OFFSET ?",
            params + [per_page, offset],
        )
        shots = [Shot.from_row(row) for row in cur.fetchall()]

    total_pages = max(1, ceil(total / per_page)) if total else 1
    return {
        "shots": shots,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
    }


def get_recent_shots(limit=None):
    cfg = current_app.config["PROJECT"]
    limit = limit or cfg["recent_activity"]["limit"]

    with db_cursor() as cur:
        cur.execute(
            "SELECT * FROM shots ORDER BY shot_datetime DESC LIMIT ?",
            (limit,),
        )
        return [Shot.from_row(row) for row in cur.fetchall()]


def get_all_shots_for_export(club=None, search=None, sort="shot_datetime_desc"):
    order = _SORT_MAP.get(sort, _SORT_MAP["shot_datetime_desc"])
    where, params = _build_filters(club, search)

    with db_cursor() as cur:
        cur.execute(
            f"SELECT * FROM shots {where} ORDER BY {order}",
            params,
        )
        return [Shot.from_row(row) for row in cur.fetchall()]
