"""Seed the database with sample shots for demonstration."""

from app import create_app
from app.config_loader import load_project_config
from app.services import shot_service

SAMPLE_SHOTS = [
    {
        "shot_datetime": "2026-06-28T09:15:00",
        "club": "Driver",
        "distance": 245,
        "deviation": 12.0,
        "surface": "Tee",
        "ball_type": "Premium",
        "notes": "Slight fade into light breeze",
    },
    {
        "shot_datetime": "2026-06-28T09:22:00",
        "club": "7-Iron",
        "distance": 158,
        "deviation": -5.0,
        "surface": "Fairway",
        "ball_type": "Premium",
        "notes": "Pin high, good contact",
    },
    {
        "shot_datetime": "2026-06-28T09:30:00",
        "club": "Pitching Wedge",
        "distance": 112,
        "deviation": 2.0,
        "surface": "Fairway",
        "ball_type": "Premium",
        "notes": "Full swing to back pin",
    },
    {
        "shot_datetime": "2026-06-29T14:00:00",
        "club": "Driver",
        "distance": 252,
        "deviation": -8.0,
        "surface": "Tee",
        "ball_type": "Distance",
        "notes": "Downwind hole, crushed it",
    },
    {
        "shot_datetime": "2026-06-29T14:10:00",
        "club": "Driver",
        "distance": 238,
        "deviation": 3.0,
        "surface": "Tee",
        "ball_type": "Distance",
        "notes": "Solid draw",
    },
    {
        "shot_datetime": "2026-06-29T14:18:00",
        "club": "Sand Wedge",
        "distance": 78,
        "deviation": None,
        "surface": "Bunker",
        "ball_type": "Soft Feel",
        "notes": "Clean escape to 8 feet",
    },
    {
        "shot_datetime": "2026-06-30T08:45:00",
        "club": "5-Iron",
        "distance": 185,
        "deviation": -3.0,
        "surface": "Rough",
        "ball_type": "Premium",
        "notes": "Punch out under trees",
    },
    {
        "shot_datetime": "2026-06-30T08:55:00",
        "club": "7-Iron",
        "distance": 162,
        "deviation": 0.0,
        "surface": "Fairway",
        "ball_type": "Premium",
        "notes": "Stuck it close",
    },
    {
        "shot_datetime": "2026-06-30T09:05:00",
        "club": "Putter",
        "distance": 12,
        "deviation": None,
        "surface": "Green",
        "ball_type": "Premium",
        "notes": "Lag putt to tap-in",
    },
    {
        "shot_datetime": "2026-06-30T09:12:00",
        "club": "Gap Wedge",
        "distance": 95,
        "deviation": 6.0,
        "surface": "Fringe",
        "ball_type": "Soft Feel",
        "notes": "Chip and run from fringe",
    },
    {
        "shot_datetime": "2026-06-30T10:00:00",
        "club": "3-Wood",
        "distance": 215,
        "deviation": -10.0,
        "surface": "Tee",
        "ball_type": "Distance",
        "notes": "Par 5 layup",
    },
    {
        "shot_datetime": "2026-06-30T10:08:00",
        "club": "Lob Wedge",
        "distance": 55,
        "deviation": 1.0,
        "surface": "Rough",
        "ball_type": "Soft Feel",
        "notes": "Flop over bunker",
    },
]


def seed():
    config = load_project_config()
    app = create_app(config)
    with app.app_context():
        existing = shot_service.get_shots(per_page=1)
        if existing["total"] > 0:
            print(f"Database already has {existing['total']} shots. Skipping seed.")
            return

        for shot in SAMPLE_SHOTS:
            shot_service.create_shot(shot)

        print(f"Seeded {len(SAMPLE_SHOTS)} sample shots.")


if __name__ == "__main__":
    seed()
