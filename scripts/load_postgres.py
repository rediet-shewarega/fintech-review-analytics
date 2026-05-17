"""
Insert cleaned + analyzed reviews into PostgreSQL (bank_reviews database).

Requires PostgreSQL running locally. Set env vars:
  PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE (default: bank_reviews)
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import BANK_APPS


def connect():
    return psycopg2.connect(
        host=os.getenv("PGHOST", "localhost"),
        port=os.getenv("PGPORT", "5432"),
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD", "postgres"),
        dbname=os.getenv("PGDATABASE", "bank_reviews"),
    )


def ensure_schema(conn) -> None:
    schema_path = ROOT / "schema.sql"
    with conn.cursor() as cur:
        cur.execute(schema_path.read_text())
    conn.commit()


def load_banks(conn) -> dict[str, int]:
    mapping: dict[str, int] = {}
    with conn.cursor() as cur:
        for app in BANK_APPS:
            cur.execute(
                """
                INSERT INTO banks (bank_name, app_name)
                VALUES (%s, %s)
                ON CONFLICT (bank_name) DO UPDATE SET app_name = EXCLUDED.app_name
                RETURNING bank_id
                """,
                (app.bank_name, app.app_name),
            )
            mapping[app.bank_name] = cur.fetchone()[0]
    conn.commit()
    return mapping


def load_reviews(conn, df: pd.DataFrame, bank_ids: dict[str, int]) -> int:
    rows = []
    for _, r in df.iterrows():
        rows.append(
            (
                int(r["review_id"]),
                bank_ids[r["bank"]],
                r["review"],
                int(r["rating"]),
                r["date"],
                r.get("sentiment_label"),
                float(r.get("sentiment_score") or 0),
                r.get("identified_theme"),
                r.get("source", "Google Play"),
            )
        )

    sql = """
        INSERT INTO reviews (
            review_id, bank_id, review_text, rating, review_date,
            sentiment_label, sentiment_score, identified_theme, source
        ) VALUES %s
        ON CONFLICT (review_id) DO NOTHING
    """
    with conn.cursor() as cur:
        execute_values(cur, sql, rows)
    conn.commit()
    return len(rows)


def verify(conn) -> None:
    queries = {
        "reviews_per_bank": """
            SELECT b.bank_name, COUNT(*) AS n
            FROM reviews r JOIN banks b ON r.bank_id = b.bank_id
            GROUP BY b.bank_name ORDER BY n DESC
        """,
        "avg_rating_per_bank": """
            SELECT b.bank_name, ROUND(AVG(r.rating)::numeric, 2) AS avg_rating
            FROM reviews r JOIN banks b ON r.bank_id = b.bank_id
            GROUP BY b.bank_name
        """,
        "null_check": """
            SELECT COUNT(*) AS null_sentiment
            FROM reviews WHERE sentiment_label IS NULL
        """,
    }
    with conn.cursor() as cur:
        for name, q in queries.items():
            cur.execute(q)
            print(f"\n{name}:")
            for row in cur.fetchall():
                print(" ", row)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        type=Path,
        default=ROOT / "data" / "processed" / "reviews_analyzed.csv",
    )
    args = parser.parse_args()

    if not args.input.exists():
        raise SystemExit(f"Missing {args.input}")

    df = pd.read_csv(args.input)
    conn = connect()
    try:
        ensure_schema(conn)
        bank_ids = load_banks(conn)
        n = load_reviews(conn, df, bank_ids)
        print(f"Inserted/attempted {n} reviews")
        verify(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
