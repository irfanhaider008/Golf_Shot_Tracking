"""Shot routes: overview, add, edit, delete."""

from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.forms.shot_form import DeleteShotForm, ShotForm
from app.security.query_params import parse_overview_params
from app.services import shot_service

shots_bp = Blueprint("shots", __name__)


@shots_bp.route("/")
def home():
    return redirect(url_for("shots.overview"))


@shots_bp.route("/shots")
def overview():
    from flask import current_app

    cfg = current_app.config["PROJECT"]
    params = parse_overview_params(request.args, cfg)

    result = shot_service.get_shots(**params)
    recent = shot_service.get_recent_shots()

    return render_template(
        "shots/overview.html",
        shots=result["shots"],
        total=result["total"],
        page=result["page"],
        per_page=result["per_page"],
        total_pages=result["total_pages"],
        club_filter=params["club"] or "",
        search=params["search"] or "",
        sort=params["sort"],
        recent_shots=recent,
    )


@shots_bp.route("/shots/add", methods=["GET", "POST"])
def add_shot():
    form = ShotForm()

    if form.validate_on_submit():
        shot_service.create_shot(form.to_cleaned_dict())
        flash("Shot logged successfully!", "success")
        return redirect(url_for("shots.overview"))

    if request.method == "GET" and not form.shot_datetime.data:
        form.shot_datetime.data = datetime.now()

    return render_template(
        "shots/form.html",
        form=form,
        form_action=url_for("shots.add_shot"),
        form_title="Log a Shot",
    )


@shots_bp.route("/shots/<int:shot_id>/edit", methods=["GET", "POST"])
def edit_shot(shot_id):
    shot = shot_service.get_shot_by_id(shot_id)
    if not shot:
        flash("Shot not found.", "danger")
        return redirect(url_for("shots.overview"))

    form = ShotForm() if request.method == "POST" else ShotForm.from_shot(shot)
    delete_form = DeleteShotForm()

    if form.validate_on_submit():
        shot_service.update_shot(shot_id, form.to_cleaned_dict())
        flash("Shot updated successfully!", "success")
        return redirect(url_for("shots.overview"))

    return render_template(
        "shots/form.html",
        form=form,
        delete_form=delete_form,
        form_action=url_for("shots.edit_shot", shot_id=shot_id),
        form_title="Edit Shot",
        shot_id=shot_id,
    )


@shots_bp.route("/shots/<int:shot_id>/delete", methods=["POST"])
def delete_shot(shot_id):
    form = DeleteShotForm()
    if not form.validate_on_submit():
        flash("Invalid or expired request. Please try again.", "danger")
        return redirect(url_for("shots.overview"))

    if shot_service.delete_shot(shot_id):
        flash("Shot deleted.", "success")
    else:
        flash("Shot not found or could not be deleted.", "danger")
    return redirect(url_for("shots.overview"))
