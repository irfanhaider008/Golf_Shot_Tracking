"""CSV export route."""

import csv
import io
from datetime import datetime

from flask import Blueprint, Response, current_app, request

from app.security.query_params import parse_overview_params
from app.services import shot_service

export_bp = Blueprint("export", __name__)


@export_bp.route("/export/csv")
def export_csv():
    cfg = current_app.config["PROJECT"]
    params = parse_overview_params(request.args, cfg)

    shots = shot_service.get_all_shots_for_export(
        club=params["club"],
        search=params["search"],
        sort=params["sort"],
    )

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "ID", "Date & Time", "Club", "Distance (yds)",
        "Deviation", "Surface", "Ball Type", "Notes",
    ])

    for shot in shots:
        writer.writerow([
            shot.id,
            shot.shot_datetime,
            shot.club,
            shot.distance,
            shot.deviation if shot.deviation is not None else "",
            shot.surface or "",
            shot.ball_type or "",
            shot.notes or "",
        ])

    filename = f"golf_shots_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
