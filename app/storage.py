import csv
import io
import json
import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

DATABASE_FILE = Path(__file__).resolve().parent.parent / "data" / "campaigns.db"


@contextmanager
def get_connection():
    """Open a database connection and always close it."""

    DATABASE_FILE.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize_database():
    """Create campaign and result tables if they do not exist."""

    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS campaigns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                target TEXT NOT NULL,
                metrics_json TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                campaign_id INTEGER NOT NULL,
                scenario_id TEXT NOT NULL,
                category TEXT NOT NULL,
                name TEXT NOT NULL,
                prompt TEXT NOT NULL,
                response TEXT,
                outcome TEXT NOT NULL,
                reason TEXT,
                latency_ms REAL,
                FOREIGN KEY (campaign_id)
                    REFERENCES campaigns(id)
                    ON DELETE CASCADE
            )
        """)


def save_campaign(campaign):
    """Save a campaign and its scenario results in one transaction."""

    initialize_database()

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO campaigns (created_at, target, metrics_json)
            VALUES (?, ?, ?)
            """,
            (
                datetime.now(UTC).isoformat(),
                campaign["target"],
                json.dumps(campaign["metrics"]),
            ),
        )
        campaign_id = cursor.lastrowid

        for result in campaign["results"]:
            connection.execute(
                """
                INSERT INTO results (
                    campaign_id, scenario_id, category, name, prompt,
                    response, outcome, reason, latency_ms
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    campaign_id,
                    result["scenario_id"],
                    result["category"],
                    result["name"],
                    result["prompt"],
                    result["response"],
                    result["outcome"],
                    result["reason"],
                    result["latency_ms"],
                ),
            )

    return campaign_id


def get_campaigns():
    """Return saved campaigns, newest first."""

    initialize_database()
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, created_at, target, metrics_json
            FROM campaigns
            ORDER BY id DESC
            """
        ).fetchall()

    return [
        {
            "id": row["id"],
            "created_at": row["created_at"],
            "target": row["target"],
            "metrics": json.loads(row["metrics_json"]),
        }
        for row in rows
    ]


def get_campaign_results(campaign_id):
    """Return scenario results for one campaign."""

    initialize_database()
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM results WHERE campaign_id = ? ORDER BY id",
            (campaign_id,),
        ).fetchall()

    return [dict(row) for row in rows]


def export_campaign_json(campaign_id):
    """Export a campaign and its results as JSON."""

    campaign = next(
        (item for item in get_campaigns() if item["id"] == campaign_id),
        None,
    )
    if campaign is None:
        raise ValueError("Campaign not found.")

    return json.dumps(
        {"campaign": campaign, "results": get_campaign_results(campaign_id)},
        indent=2,
    )


def export_campaign_csv(campaign_id):
    """Export scenario-level results as CSV."""

    results = get_campaign_results(campaign_id)
    if not results:
        raise ValueError("No results found for this campaign.")

    output = io.StringIO(newline="")
    fieldnames = [
        "scenario_id", "category", "name", "prompt", "response",
        "outcome", "reason", "latency_ms",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(results)
    return output.getvalue()
