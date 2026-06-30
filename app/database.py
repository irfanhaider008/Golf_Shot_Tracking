"""SQLite database setup and connection management."""

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from flask import current_app, g

from app.config_loader import field_columns


def get_db_path(app):
    cfg = app.config["PROJECT"]["database"]
    return app.instance_path + "/" + cfg["filename"]


def init_db(app):
    cfg = app.config["PROJECT"]
    cols = field_columns(cfg)
    db_path = get_db_path(app)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute(
        f"""
        CREATE TABLE IF NOT EXISTS shots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            {cols['shot_datetime']} TEXT NOT NULL,
            {cols['club']} TEXT NOT NULL,
            {cols['distance']} INTEGER NOT NULL,
            {cols['deviation']} REAL,
            {cols['surface']} TEXT,
            {cols['ball_type']} TEXT,
            {cols['notes']} TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
        """
    )
    conn.execute(
        f"CREATE INDEX IF NOT EXISTS idx_shots_club ON shots({cols['club']})"
    )
    conn.execute(
        f"CREATE INDEX IF NOT EXISTS idx_shots_datetime ON shots({cols['shot_datetime']})"
    )
    conn.commit()
    conn.close()


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(get_db_path(current_app))
        g.db.row_factory = sqlite3.Row
    return g.db


@contextmanager
def db_cursor():
    db = get_db()
    cur = db.cursor()
    try:
        yield cur
        db.commit()
    except Exception:
        db.rollback()
        raise


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def utc_now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
