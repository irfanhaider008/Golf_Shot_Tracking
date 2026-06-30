# Golf Shot Tracker

A lightweight Flask web app for logging golf shots, viewing statistics, and exporting data to CSV.

## Features

- Log, edit, and delete shots (club, distance, deviation, surface, notes, and more)
- Filter, sort, search, and paginate your shot history
- Per-club statistics with pie, bar, and line charts
- CSV export, dark mode, and recent activity sidebar

## Security

- **CSRF protection** on all POST forms via Flask-WTF
- **Server-side validation** with WTForms (required fields, ranges, allowed choices)
- **Input sanitization** strips control characters, HTML tags, and SQL LIKE wildcards
- **SQL injection prevention** — all queries use parameterized `?` placeholders; sort/filter values are whitelisted
- **XSS protection** — Jinja2 auto-escapes template output (never use `|safe` on user content)

## Requirements

- Python 3.10+

## Setup & Run

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/Golf_Shot_Tracking.git
cd Golf_Shot_Tracking

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# (Optional) Load sample data
python seed.py

# Start the development server
python run.py
```

Open **http://127.0.0.1:5000** in your browser.

The SQLite database is created automatically at `instance/golf_shots.db` on first run.

## Configuration

All project settings (clubs, colors, field names, pagination, routes) are defined in the YAML block inside **`PROJECT_GUIDE.md`**. Edit that file and restart the server — no code changes needed.

> **Production:** Set a strong `secret_key` in `PROJECT_GUIDE.md` and disable debug mode before deploying.

## Project Structure

```
app/
  forms/          Flask-WTF forms (CSRF + validation)
  security/       Input sanitization & query-param validation
  services/       Database queries (parameterized SQL)
  routes/         Flask blueprints
templates/        Jinja2 HTML templates
static/           CSS and JavaScript
PROJECT_GUIDE.md  Single source of truth for configuration
TECHNICAL_DECISIONS.md  Design rationale, alternatives, and AI collaboration notes
```

## Documentation

| Document | Contents |
|----------|----------|
| [PROJECT_GUIDE.md](PROJECT_GUIDE.md) | Configuration, architecture, data model, setup |
| [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md) | Key decisions, alternatives considered, AI collaboration summary |

## License

MIT
