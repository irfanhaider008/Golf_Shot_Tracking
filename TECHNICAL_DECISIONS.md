# Golf Shot Tracker — Technical Decisions & Development Notes

This document records the reasoning behind major design choices, alternatives that were evaluated, and how AI-assisted development shaped the project. It complements **`PROJECT_GUIDE.md`** (implementation and configuration) and **`README.md`** (setup and usage).

---

## 1. Key Technical Decisions

### 1.1 Data Model

**Decision:** A single `shots` table with a flat, column-oriented schema (datetime, club, distance, optional deviation/surface/ball type/notes).

**Rationale:** The domain is a personal activity log, not a relational golf-course or round-management system. One row per shot keeps CRUD, filtering, and aggregation straightforward. Optional fields are nullable rather than normalized into separate tables, which avoids join overhead for a small dataset.

**Alternatives considered:** See [§2.1](#21-data-model).

---

### 1.2 Database & Persistence

**Decision:** SQLite via Python’s `sqlite3` module, with parameterized queries and an idempotent schema created on startup in `instance/golf_shots.db`.

**Rationale:** The requirements explicitly allow SQLite and prohibit external database infrastructure. Raw `sqlite3` keeps dependencies minimal and makes the persistence layer transparent. Parameterized `?` placeholders prevent SQL injection without ORM overhead.

**Alternatives considered:** See [§2.2](#22-database--persistence).

---

### 1.3 Project Structure & Architecture

**Decision:** Flask application factory, feature blueprints (`shots`, `stats`, `export`), a service layer for data access, and configuration loaded from a YAML block in `PROJECT_GUIDE.md`.

**Rationale:** Blueprints isolate routes by feature. Services centralize SQL and prevent duplicate queries in templates and routes. Parsing config from `PROJECT_GUIDE.md` gives one documented place to change clubs, colors, field names, and routes without hunting through Python files—matching the project’s “single source of truth” requirement.

**Alternatives considered:** See [§2.3](#23-project-structure--architecture).

---

### 1.4 UI Design

**Decision:** Server-rendered Jinja2 templates with reusable components, CSS custom properties for theming, a golf-inspired palette (fairway green + gold accent), responsive layout, and dark mode persisted in `localStorage`.

**Rationale:** SSR fits Flask’s strengths and avoids a separate frontend build step. CSS variables allow light/dark themes from config without duplicating stylesheets. Component partials (`shot_form`, `pagination`, `recent_activity`) reduce template duplication. Pagination replaces in-table scrolling so each page of records fits the layout without nested scroll regions.

**Alternatives considered:** See [§2.4](#24-ui-design).

---

### 1.5 Charting

**Decision:** Chart.js loaded from CDN on the statistics page only, with data supplied by server-side aggregation and a JSON API (`/api/stats`).

**Rationale:** Chart.js is lightweight, well-documented, and supports pie, bar, and line charts out of the box—matching the requirements. Server-side aggregation in `stats_service.py` keeps chart logic decoupled from SQL in routes and ensures consistent numbers between the HTML table and charts.

**Alternatives considered:** See [§2.5](#25-charting).

---

### 1.6 Security

**Decision:** Flask-WTF for CSRF and form validation, a dedicated `app/security/` module for input sanitization and query-parameter whitelisting, and Jinja2 auto-escaping for output.

**Rationale:** Flask-WTF is the standard, lightweight choice for Flask form security. Sanitization (strip HTML/control chars, neutralize LIKE wildcards) adds defense in depth beyond validation. Whitelisting sort keys and club filters closes common injection vectors even with parameterized SQL.

**Alternatives considered:** See [§2.6](#26-security).

---

## 2. Alternatives Considered

### 2.1 Data Model

| Alternative | Why rejected |
|-------------|--------------|
| Normalized schema (rounds, holes, shots) | Over-engineered for a shot log; adds joins and UI complexity without requirement benefit |
| JSON file persistence | Harder to query, filter, sort, and aggregate; SQLite is equally zero-infrastructure |
| Separate tables for clubs/surfaces | Config-driven dropdowns suffice; no need for referential integrity at this scale |

### 2.2 Database & Persistence

| Alternative | Why rejected |
|-------------|--------------|
| SQLAlchemy ORM | Heavier dependency and abstraction for a single-table app; raw SQL with parameters is sufficient and explicit |
| External PostgreSQL/MySQL | Violates “no external database infrastructure” constraint |
| Manual migration tool (Alembic) | Schema is stable and created idempotently; migrations add complexity for a coursework-scale app |

### 2.3 Project Structure & Architecture

| Alternative | Why rejected |
|-------------|--------------|
| Monolithic `app.py` | Does not scale to multiple features; harder to test and maintain |
| Separate `config.yaml` file | Duplicates documentation; `PROJECT_GUIDE.md` embeds config and explains it in one place |
| REST-only API + SPA frontend | Exceeds scope; SSR meets all requirements with less tooling |

### 2.4 UI Design

| Alternative | Why rejected |
|-------------|--------------|
| React/Vue SPA | Requires build pipeline and API-first design; unnecessary for a lightweight Flask app |
| Bootstrap/Tailwind CDN | Custom CSS with theme variables gives a distinct golf aesthetic without framework weight |
| Fixed viewport with inner table scroll | Initial approach clipped pagination and action buttons; pagination is the correct navigation model for records |
| Full-page vertical scroll for records | User requested no record scrolling; pagination handles navigation instead |

### 2.5 Charting

| Alternative | Why rejected |
|-------------|--------------|
| Server-rendered matplotlib/plotly images | Static images; no interactivity; harder to style consistently with the UI |
| D3.js from scratch | Steeper learning curve and more code for standard pie/bar/line charts |
| Inline chart data only in templates | JSON API enables reuse and keeps template logic thin |

### 2.6 Security

| Alternative | Why rejected |
|-------------|--------------|
| Manual CSRF tokens | Reinventing Flask-WTF; more error-prone |
| Client-side validation only | Bypassable; server-side validation is mandatory |
| Bleach library for HTML sanitization | Extra dependency; regex stripping of tags and control chars is sufficient for plain-text notes |
| ORM “automatic” SQL injection protection | Still requires disciplined query construction; explicit parameter binding was chosen regardless |

---

## 3. AI Collaboration

AI (Cursor Agent) was used as a pair-programming assistant across architecture, implementation, iteration, and documentation. The process was iterative: an initial scaffold was built, then refined based on user feedback and runtime verification.

### 3.1 Initial build

**Prompt (summary):** Build a full Golf Shot Tracker with Flask, Jinja2, SQLite—CRUD, statistics, charts, pagination, CSV export, dark mode, and a `PROJECT_GUIDE.md` as the single configuration source.

**What worked:** A modular layout emerged quickly: blueprints, service layer, config loader parsing YAML from the guide, WTForms-ready structure, and Chart.js integration. Starting with `PROJECT_GUIDE.md` as config source aligned implementation with the stated requirement from day one.

**Refinement:** The first pass used manual validation; a later prompt explicitly required Flask-WTF, sanitization, and CSRF—leading to `app/forms/` and `app/security/` without restructuring the whole app.

### 3.2 Layout and scrolling

**Prompt (summary):** Fix the UI so header and footer stay visible; avoid scrolling to see records.

**What worked:** A flex-based `app-shell` with fixed header/footer and a constrained main content area addressed the viewport goal.

**Correction required:** A follow-up removed record scrolling in favor of pagination, but `overflow: hidden` on nested containers **hid the Edit column and pagination footer**. The fix was to drop clipping on the shots page, widen the container (`container-wide`, 1600px), compact table columns, and let pagination—not inner scroll—handle record navigation. This reversed part of the viewport-locking strategy for `/shots` specifically while keeping header/footer fixed.

**Design takeaway:** “No scrolling” was interpreted at two levels (page vs. table). Clarifying that **pagination replaces table scroll**, while the shell may still scroll if content exceeds the viewport, resolved the conflict.

### 3.3 Security hardening

**Prompt (summary):** Add practical security—input sanitization, SQL injection prevention, XSS awareness, Flask-WTF validation—and a GitHub-ready README.

**What worked:** Layered approach: WTForms for forms, whitelisted query params, sanitized notes/search, parameterized SQL throughout. Tests confirmed CSRF rejection and HTML stripping in stored notes.

**No major reversal:** Security layered onto existing services rather than replacing the architecture.

### 3.4 Documentation

**Prompt (summary):** Document key decisions, alternatives, and AI collaboration for submission.

**Outcome:** This file, linked from `README.md`, captures rationale without duplicating the config reference in `PROJECT_GUIDE.md`.

### 3.5 Reasoning patterns that proved useful

1. **Start with requirements mapping** — Each feature (CRUD, stats, export) mapped to a blueprint and service before UI polish.
2. **Verify with tests** — Route smoke tests and CSRF/s sanitization checks caught regressions after layout changes.
3. **Prefer correction over rewrite** — Layout and security issues were fixed surgically (CSS specificity, container width) rather than rebuilding the stack.
4. **Treat AI output as draft** — User feedback on hidden UI elements and scrolling behavior drove concrete CSS and template changes the initial AI layout did not anticipate.

---

## 4. Document Map

| Document | Purpose |
|----------|---------|
| `README.md` | Quick start, features, security summary |
| `PROJECT_GUIDE.md` | Configuration, architecture, data model, roadmap |
| `TECHNICAL_DECISIONS.md` | Decision rationale, alternatives, development process (this file) |

---

*Last updated to reflect the current Flask + SQLite + Flask-WTF implementation.*
