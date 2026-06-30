"""Statistics and aggregation queries."""

from flask import current_app

from app.config_loader import field_columns
from app.database import db_cursor


def get_club_statistics():
    """Per-club stats: avg, min, max, count."""
    cols = field_columns(current_app.config["PROJECT"])
    club_col = cols["club"]
    dist_col = cols["distance"]

    with db_cursor() as cur:
        cur.execute(
            f"""
            SELECT
                {club_col} AS club,
                COUNT(*) AS shot_count,
                ROUND(AVG({dist_col}), 1) AS avg_distance,
                MIN({dist_col}) AS min_distance,
                MAX({dist_col}) AS max_distance
            FROM shots
            GROUP BY {club_col}
            ORDER BY shot_count DESC, {club_col} ASC
            """
        )
        return [dict(row) for row in cur.fetchall()]


def get_favorite_club():
    """Club with the highest shot count."""
    stats = get_club_statistics()
    return stats[0] if stats else None


def get_overall_summary():
    with db_cursor() as cur:
        cur.execute(
            """
            SELECT
                COUNT(*) AS total_shots,
                ROUND(AVG(distance), 1) AS overall_avg,
                MIN(distance) AS overall_min,
                MAX(distance) AS overall_max
            FROM shots
            """
        )
        row = cur.fetchone()
        return dict(row) if row else {}


def get_distance_trend():
    """Daily average distance for line chart."""
    cols = field_columns(current_app.config["PROJECT"])
    dt_col = cols["shot_datetime"]

    with db_cursor() as cur:
        cur.execute(
            f"""
            SELECT
                DATE({dt_col}) AS shot_date,
                ROUND(AVG(distance), 1) AS avg_distance,
                COUNT(*) AS shot_count
            FROM shots
            GROUP BY DATE({dt_col})
            ORDER BY shot_date ASC
            """
        )
        return [dict(row) for row in cur.fetchall()]


def get_chart_data():
    """Combined data for pie, bar, and line charts."""
    club_stats = get_club_statistics()
    trend = get_distance_trend()
    favorite = get_favorite_club()
    summary = get_overall_summary()

    return {
        "club_stats": club_stats,
        "trend": trend,
        "favorite_club": favorite,
        "summary": summary,
        "pie": {
            "labels": [s["club"] for s in club_stats],
            "data": [s["shot_count"] for s in club_stats],
        },
        "bar": {
            "labels": [s["club"] for s in club_stats],
            "data": [s["avg_distance"] for s in club_stats],
        },
        "line": {
            "labels": [t["shot_date"] for t in trend],
            "data": [t["avg_distance"] for t in trend],
        },
    }
