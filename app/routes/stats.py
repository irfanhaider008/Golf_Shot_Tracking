"""Statistics routes and JSON API."""

from flask import Blueprint, jsonify, render_template

from app.services import shot_service, stats_service

stats_bp = Blueprint("stats", __name__)


@stats_bp.route("/stats")
def statistics():
    chart_data = stats_service.get_chart_data()
    return render_template(
        "stats/index.html",
        club_stats=chart_data["club_stats"],
        favorite=chart_data["favorite_club"],
        summary=chart_data["summary"],
        chart_data=chart_data,
    )


@stats_bp.route("/api/stats")
def api_stats():
    return jsonify(stats_service.get_chart_data())


@stats_bp.route("/api/recent")
def api_recent():
    shots = shot_service.get_recent_shots()
    return jsonify([s.to_dict() for s in shots])
