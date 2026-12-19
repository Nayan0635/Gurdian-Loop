import sqlite3
from datetime import date
from pathlib import Path

DB_PATH = Path(__file__).parent / "agent_runs.db"
DAILY_CAP_USD = 2.00  # adjust to your budget

class CostCapExceeded(Exception):
    pass

def get_spend_today() -> float:
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        """SELECT COALESCE(SUM(cost_usd), 0.0) FROM steps
           WHERE DATE(run_id) = DATE('now')
           OR run_id IN (
               SELECT run_id FROM runs WHERE DATE(started_at) = DATE('now')
           )"""
    ).fetchone()
    conn.close()
    return row[0] if row else 0.0

def check_budget(projected_cost: float, cap: float = DAILY_CAP_USD) -> bool:
    """Raises CostCapExceeded if spend + projected_cost would exceed cap."""
    spent = get_spend_today()
    if spent + projected_cost > cap:
        raise CostCapExceeded(
            f"Blocked: spent=${spent:.4f} + projected=${projected_cost:.4f} > cap=${cap:.4f}"
        )
    return True

if __name__ == "__main__":
    try:
        check_budget(0.01, cap=0.0)
        print("FAIL: should have blocked")
    except CostCapExceeded as e:
        print(f"PASS: {e}")