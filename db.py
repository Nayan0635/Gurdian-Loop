import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "agent_runs.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    run_id TEXT PRIMARY KEY,
    project TEXT NOT NULL,
    started_at TEXT NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS steps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    step_name TEXT NOT NULL,
    model TEXT,
    tokens_in INTEGER DEFAULT 0,
    tokens_out INTEGER DEFAULT 0,
    cost_usd REAL DEFAULT 0.0,
    latency_ms INTEGER DEFAULT 0,
    ok INTEGER NOT NULL,
    FOREIGN KEY (run_id) REFERENCES runs(run_id)
);

CREATE TABLE IF NOT EXISTS rollbacks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    action_desc TEXT NOT NULL,
    outcome TEXT NOT NULL,
    FOREIGN KEY (run_id) REFERENCES runs(run_id)
);
"""

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_conn()
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()

def log_run(run_id: str, project: str, started_at: str, status: str = "running"):
    conn = get_conn()
    conn.execute(
        "INSERT INTO runs (run_id, project, started_at, status) VALUES (?, ?, ?, ?)",
        (run_id, project, started_at, status),
    )
    conn.commit()
    conn.close()

def log_step(run_id, step_name, model, tokens_in, tokens_out, cost_usd, latency_ms, ok: bool):
    conn = get_conn()
    conn.execute(
        """INSERT INTO steps
           (run_id, step_name, model, tokens_in, tokens_out, cost_usd, latency_ms, ok)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (run_id, step_name, model, tokens_in, tokens_out, cost_usd, latency_ms, int(ok)),
    )
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print(f"Initialized {DB_PATH}")