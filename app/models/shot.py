"""Shot data model."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Shot:
    id: Optional[int]
    shot_datetime: str
    club: str
    distance: int
    deviation: Optional[float] = None
    surface: Optional[str] = None
    ball_type: Optional[str] = None
    notes: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    @classmethod
    def from_row(cls, row):
        return cls(
            id=row["id"],
            shot_datetime=row["shot_datetime"],
            club=row["club"],
            distance=row["distance"],
            deviation=row["deviation"],
            surface=row["surface"],
            ball_type=row["ball_type"],
            notes=row["notes"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def to_dict(self):
        return {
            "id": self.id,
            "shot_datetime": self.shot_datetime,
            "club": self.club,
            "distance": self.distance,
            "deviation": self.deviation,
            "surface": self.surface,
            "ball_type": self.ball_type,
            "notes": self.notes,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
