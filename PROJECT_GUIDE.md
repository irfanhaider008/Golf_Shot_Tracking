# Golf Shot Tracker — Project Guide

> **Single source of truth.** All project-wide configuration lives in the YAML block below.
> The application reads this file at startup via `app/config_loader.py`.
> Change values here and restart the app — no other file needs editing for config changes.
>
> For design rationale, alternatives, and AI collaboration notes, see **`TECHNICAL_DECISIONS.md`**.

---

## Project Configuration

```yaml
# PROJECT_CONFIG — do not rename this fenced block
app:
  name: "Golf Shot Tracker"
  secret_key: "dev-change-me-in-production"
  debug: true
  host: "127.0.0.1"
  port: 5000

database:
  filename: "golf_shots.db"
  path: "instance"

pagination:
  per_page: 10
  per_page_options: [5, 10, 25, 50]

recent_activity:
  limit: 5

clubs:
  - Driver
  - 3-Wood
  - 5-Wood
  - 3-Iron
  - 4-Iron
  - 5-Iron
  - 6-Iron
  - 7-Iron
  - 8-Iron
  - 9-Iron
  - Pitching Wedge
  - Gap Wedge
  - Sand Wedge
  - Lob Wedge
  - Putter

surfaces:
  - Tee
  - Fairway
  - Rough
  - Bunker
  - Green
  - Fringe

ball_types:
  - Premium
  - Distance
  - Soft Feel
  - Practice
  - Other

fields:
  shot_datetime:
    column: shot_datetime
    label: "Date & Time"
    required: true
  club:
    column: club
    label: "Club"
    required: true
  distance:
    column: distance
    label: "Distance (yards)"
    required: true
    min: 1
    max: 500
  deviation:
    column: deviation
    label: "Left/Right Deviation (yards)"
    required: false
    min: -100
    max: 100
  surface:
    column: surface
    label: "Surface"
    required: false
  ball_type:
    column: ball_type
    label: "Ball Type"
    required: false
  notes:
    column: notes
    label: "Notes"
    required: false
    max_length: 500

sort_options:
  - value: shot_datetime_desc
    label: "Newest First"
  - value: shot_datetime_asc
    label: "Oldest First"
  - value: distance_desc
    label: "Distance (High to Low)"
  - value: distance_asc
    label: "Distance (Low to High)"
  - value: club_asc
    label: "Club (A–Z)"

theme:
  light:
    primary: "#1B5E20"
    primary_light: "#2E7D32"
    accent: "#C9A227"
    accent_dark: "#A6851F"
    background: "#F4F7F4"
    surface: "#FFFFFF"
    text: "#1A2E1A"
    text_muted: "#5A6B5A"
    border: "#C8D9C8"
    success: "#2E7D32"
    danger: "#C62828"
    warning: "#F9A825"
  dark:
    primary: "#66BB6A"
    primary_light: "#81C784"
    accent: "#FFD54F"
    accent_dark: "#FFC107"
    background: "#0D1F0D"
    surface: "#1A2E1A"
    text: "#E8F5E9"
    text_muted: "#A5D6A7"
    border: "#2E4A2E"
    success: "#66BB6A"
    danger: "#EF5350"
    warning: "#FFB74D"

charts:
  pie:
    label: "Shots by Club"
    colors:
      - "#1B5E20"
      - "#2E7D32"
      - "#388E3C"
      - "#43A047"
      - "#4CAF50"
      - "#66BB6A"
      - "#81C784"
      - "#A5D6A7"
      - "#C9A227"
      - "#FFD54F"
      - "#8D6E63"
      - "#5D4037"
      - "#795548"
      - "#A1887F"
      - "#BCAAA4"
  bar:
    label: "Average Distance by Club"
  line:
    label: "Distance Trend Over Time"

routes:
  home: "/"
  overview: "/shots"
  add_shot: "/shots/add"
  edit_shot: "/shots/<int:shot_id>/edit"
  delete_shot: "/shots/<int:shot_id>/delete"
  stats: "/stats"
  export_csv: "/export/csv"
  api_stats: "/api/stats"
  api_recent: "/api/recent"
```

---

## 1. Architecture Overview

```
Golf_Shot_Tracking/
├── PROJECT_GUIDE.md          # ← Configuration & documentation (this file)
├── requirements.txt
├── run.py                      # Application entry point
├── app/
│   ├── __init__.py             # Flask factory
│   ├── config_loader.py        # Parses YAML from this guide
│   ├── database.py             # SQLite connection & schema
│   ├── forms/                  # Flask-WTF forms (CSRF + validation)
│   ├── security/               # Input sanitization & query validation
│   ├── models/
│   │   └── shot.py             # Shot dataclass
│   ├── services/
│   │   ├── shot_service.py     # CRUD & queries
│   │   └── stats_service.py    # Aggregations & favorites
│   ├── routes/
│   │   ├── shots.py            # Overview, CRUD
│   │   ├── stats.py            # Statistics page & API
│   │   └── export.py           # CSV export
│   └── utils/
│       └── helpers.py            # Shared utilities
├── templates/
│   ├── base.html
│   ├── components/             # Reusable partials
│   ├── shots/
│   └── stats/
└── static/
    ├── css/
    └── js/
```

### Design Principles

| Principle | Implementation |
|-----------|----------------|
| Single config source | All tunables in the YAML block above |
| Modular routes | Flask blueprints per feature area |
| Reusable UI | Jinja2 `components/` partials |
| No duplicate queries | Service layer with parameterized SQL |
| Validation centralised | `app/forms/` (Flask-WTF) driven by `fields` config |

---

## 2. Data Model

### Table: `shots`

| Column | Type | Constraints | Config Key |
|--------|------|-------------|------------|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | — |
| `shot_datetime` | TEXT (ISO 8601) | NOT NULL | `fields.shot_datetime` |
| `club` | TEXT | NOT NULL | `fields.club` |
| `distance` | INTEGER | NOT NULL | `fields.distance` |
| `deviation` | REAL | NULLABLE | `fields.deviation` |
| `surface` | TEXT | NULLABLE | `fields.surface` |
| `ball_type` | TEXT | NULLABLE | `fields.ball_type` |
| `notes` | TEXT | NULLABLE | `fields.notes` |
| `created_at` | TEXT | DEFAULT CURRENT_TIMESTAMP | — |
| `updated_at` | TEXT | DEFAULT CURRENT_TIMESTAMP | — |

Column names are read from `fields.*.column` in the config block so renaming a field in this guide propagates automatically.

---

## 3. Features

### 3.1 Log a Shot (Add / Update / Delete)

- Form at `/shots/add` and `/shots/<id>/edit`
- Required: date/time, club, distance
- Optional: deviation, surface, ball type, notes
- Server-side validation with user-friendly flash messages
- Delete with confirmation modal

### 3.2 Overview (`/shots`)

- Paginated shot list
- Filter by club
- Sort by date, distance, or club
- Search notes (case-insensitive substring)
- Recent activity sidebar (last N shots, N from `recent_activity.limit`)

### 3.3 Statistics (`/stats`)

Per-club metrics:
- Average distance
- Minimum distance
- Maximum distance
- Total shot count
- **Favorite club** — club with the most logged shots

Visualizations (Chart.js):
- **Pie** — shot distribution by club
- **Bar** — average distance per club
- **Line** — distance trend over time

### 3.4 Export

- CSV download at `/export/csv` respecting current filters

### 3.5 Dark Mode

- Toggle persisted in `localStorage`
- CSS variables from `theme.light` / `theme.dark` config

---

## 4. Development Setup

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the application
python run.py

# 4. Open browser
open http://127.0.0.1:5000
```

The SQLite database is created automatically in `instance/golf_shots.db` on first run.

---

## 5. Coding Standards

1. **Config first** — never hard-code clubs, colors, field names, or routes; import from `current_app.config["PROJECT"]`
2. **Parameterized SQL** — always use `?` placeholders
3. **Flash messages** — `success`, `danger`, `warning` categories
4. **Blueprint isolation** — each route file owns one feature
5. **Template components** — shared markup in `templates/components/`
6. **No N+1 queries** — stats computed in single aggregation queries

---

## 5.1 Security

| Threat | Mitigation |
|--------|------------|
| SQL injection | Parameterized queries (`?`); sort/filter values whitelisted in `app/security/query_params.py` |
| XSS | Jinja2 auto-escaping; notes sanitized in `app/security/sanitize.py`; never use `\|safe` on user data |
| CSRF | Flask-WTF `CSRFProtect` on all POST routes |
| Invalid input | Flask-WTF forms in `app/forms/` with server-side validators |

---

## 6. Persistence Strategy

- **Engine:** SQLite 3 via Python `sqlite3` stdlib
- **Location:** `{database.path}/{database.filename}`
- **Migrations:** Schema created idempotently in `database.py` on startup
- **No external DB** required

---

## 7. UI Organization

| Page | Template | Key Components |
|------|----------|----------------|
| Overview | `shots/overview.html` | `shot_table`, `filters`, `pagination`, `recent_activity` |
| Add/Edit | `shots/form.html` | `shot_form`, `flash_messages` |
| Statistics | `stats/index.html` | `stat_cards`, `charts`, `club_table` |
| Layout | `base.html` | `navbar`, `theme_toggle` |

Color scheme: deep fairway green (`primary`), gold accent (`accent`), clean white/dark surfaces — evoking a golf course aesthetic.

---

## 8. Implementation Roadmap

| Phase | Status | Items |
|-------|--------|-------|
| 1 — Foundation | ✅ | Config loader, DB schema, Flask factory |
| 2 — CRUD | ✅ | Shot form, validation, add/edit/delete |
| 3 — Overview | ✅ | List, filter, sort, search, pagination |
| 4 — Statistics | ✅ | Per-club stats, charts, favorite club |
| 5 — Polish | ✅ | Dark mode, CSV export, recent activity, responsive UI |

---

## 9. Changing Configuration

| Want to change… | Edit in YAML block |
|-----------------|-------------------|
| Club dropdown options | `clubs` |
| Surface / ball type options | `surfaces`, `ball_types` |
| Field labels or DB columns | `fields.*` |
| Distance validation range | `fields.distance.min/max` |
| Page size | `pagination.per_page` |
| Theme colors | `theme.light` / `theme.dark` |
| Chart colors | `charts.pie.colors` |
| URL paths | `routes.*` |

After editing, restart the Flask server. No Python source changes required.

---

## 10. API Endpoints (JSON)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/stats` | GET | Club statistics for charts |
| `/api/recent` | GET | Recent shots for dashboard widgets |

---

*Golf Shot Tracker — built with Flask, Jinja2, SQLite, and Chart.js.*
