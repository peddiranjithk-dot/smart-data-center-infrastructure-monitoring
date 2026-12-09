"""SQLite helpers for readings and alerts."""
import sqlite3
from contextlib import contextmanager

from config import DB_PATH


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_conn() as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL DEFAULT (datetime('now')),
                rack TEXT NOT NULL,
                temperature REAL, humidity REAL, power REAL, cpu_load REAL
            );
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL DEFAULT (datetime('now')),
                rack TEXT NOT NULL,
                metric TEXT NOT NULL,
                value REAL NOT NULL,
                level TEXT NOT NULL,
                acknowledged INTEGER NOT NULL DEFAULT 0
            );
            CREATE INDEX IF NOT EXISTS idx_readings_rack_ts ON readings(rack, ts);
            """
        )


def add_reading(rack, temperature, humidity, power, cpu_load):
    with get_conn() as c:
        c.execute(
            "INSERT INTO readings (rack, temperature, humidity, power, cpu_load) VALUES (?,?,?,?,?)",
            (rack, temperature, humidity, power, cpu_load),
        )


def add_alert(rack, metric, value, level):
    with get_conn() as c:
        c.execute(
            "INSERT INTO alerts (rack, metric, value, level) VALUES (?,?,?,?)",
            (rack, metric, value, level),
        )


def latest_per_rack():
    with get_conn() as c:
        rows = c.execute(
            """SELECT r.* FROM readings r
               JOIN (SELECT rack, MAX(id) mid FROM readings GROUP BY rack) m
               ON r.id = m.mid ORDER BY r.rack"""
        ).fetchall()
    return [dict(r) for r in rows]


def history(rack, limit=60):
    with get_conn() as c:
        rows = c.execute(
            "SELECT * FROM readings WHERE rack=? ORDER BY id DESC LIMIT ?",
            (rack, limit),
        ).fetchall()
    return [dict(r) for r in reversed(rows)]


def recent_alerts(limit=30, only_open=False):
    sql = "SELECT * FROM alerts"
    if only_open:
        sql += " WHERE acknowledged=0"
    sql += " ORDER BY id DESC LIMIT ?"
    with get_conn() as c:
        return [dict(r) for r in c.execute(sql, (limit,)).fetchall()]


def ack_alert(alert_id):
    with get_conn() as c:
        c.execute("UPDATE alerts SET acknowledged=1 WHERE id=?", (alert_id,))


def last_alert_for(rack, metric):
    with get_conn() as c:
        row = c.execute(
            "SELECT * FROM alerts WHERE rack=? AND metric=? ORDER BY id DESC LIMIT 1",
            (rack, metric),
        ).fetchone()
    return dict(row) if row else None
