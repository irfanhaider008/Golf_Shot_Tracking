"""Flask-WTF forms with CSRF protection and server-side validation."""

from datetime import datetime

from flask import current_app
from flask_wtf import FlaskForm
from wtforms import (
    DateTimeLocalField,
    FloatField,
    IntegerField,
    SelectField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Optional, ValidationError

from app.security.sanitize import sanitize_notes


def _field_spec(name):
    return current_app.config["PROJECT"]["fields"][name]


class ShotForm(FlaskForm):
    """Shot create/update form — CSRF token included automatically."""

    shot_datetime = DateTimeLocalField(
        "Date & Time",
        validators=[DataRequired(message="Date & Time is required.")],
        format="%Y-%m-%dT%H:%M",
    )
    club = SelectField("Club", validators=[DataRequired(message="Club is required.")])
    distance = IntegerField(
        "Distance (yards)",
        validators=[DataRequired(message="Distance is required.")],
    )
    deviation = FloatField("Left/Right Deviation (yards)", validators=[Optional()])
    surface = SelectField("Surface", validators=[Optional()])
    ball_type = SelectField("Ball Type", validators=[Optional()])
    notes = TextAreaField("Notes", validators=[Optional()])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        cfg = current_app.config["PROJECT"]
        self.club.choices = [(c, c) for c in cfg["clubs"]]
        self.surface.choices = [("", "Select surface…")] + [
            (s, s) for s in cfg["surfaces"]
        ]
        self.ball_type.choices = [("", "Select ball type…")] + [
            (b, b) for b in cfg["ball_types"]
        ]

    def validate_distance(self, field):
        spec = _field_spec("distance")
        if field.data is None:
            return
        if field.data < spec["min"] or field.data > spec["max"]:
            raise ValidationError(
                f"Distance must be between {spec['min']} and {spec['max']} yards."
            )

    def validate_deviation(self, field):
        if field.data is None:
            return
        spec = _field_spec("deviation")
        if field.data < spec["min"] or field.data > spec["max"]:
            raise ValidationError(
                f"Deviation must be between {spec['min']} and {spec['max']} yards."
            )

    def validate_club(self, field):
        allowed = current_app.config["PROJECT"]["clubs"]
        if field.data not in allowed:
            raise ValidationError("Select a valid club from the list.")

    def validate_surface(self, field):
        if not field.data:
            return
        allowed = current_app.config["PROJECT"]["surfaces"]
        if field.data not in allowed:
            raise ValidationError("Select a valid surface from the list.")

    def validate_ball_type(self, field):
        if not field.data:
            return
        allowed = current_app.config["PROJECT"]["ball_types"]
        if field.data not in allowed:
            raise ValidationError("Select a valid ball type from the list.")

    def validate_notes(self, field):
        if not field.data:
            return
        max_len = _field_spec("notes")["max_length"]
        if len(field.data) > max_len:
            raise ValidationError(f"Notes cannot exceed {max_len} characters.")

    def to_cleaned_dict(self):
        """Return sanitized data ready for the database layer."""
        dt = self.shot_datetime.data
        if isinstance(dt, datetime):
            dt_str = dt.strftime("%Y-%m-%dT%H:%M:%S")
        else:
            dt_str = str(dt)

        return {
            "shot_datetime": dt_str,
            "club": self.club.data,
            "distance": self.distance.data,
            "deviation": self.deviation.data,
            "surface": self.surface.data or None,
            "ball_type": self.ball_type.data or None,
            "notes": sanitize_notes(
                self.notes.data,
                max_length=_field_spec("notes")["max_length"],
            ),
        }

    @classmethod
    def from_shot(cls, shot):
        form = cls()
        form.shot_datetime.data = datetime.fromisoformat(shot.shot_datetime)
        form.club.data = shot.club
        form.distance.data = shot.distance
        form.deviation.data = shot.deviation
        form.surface.data = shot.surface or ""
        form.ball_type.data = shot.ball_type or ""
        form.notes.data = shot.notes or ""
        return form


class DeleteShotForm(FlaskForm):
    """CSRF-protected delete confirmation."""

    pass
