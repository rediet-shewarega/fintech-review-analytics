"""PostgreSQL schema and loading utilities."""

from __future__ import annotations

import os
from typing import Dict

import pandas as pd
from sqlalchemy import create_engine, text


def build_db_url() -> str:
    """Build SQLAlchemy URL from environment variables."""
    host = os.getenv("PGHOST", "localhost")
    port = os.getenv("PGPORT", "5432")
    user = os.getenv("PGUSER", "postgres")
    password = os.getenv("PGPASSWORD", "postgres")
    database = os.getenv("PGDATABASE", "bank_reviews")
    return f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{database}"


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS banks (
    bank_id SERIAL PRIMARY KEY,
    bank_name VARCHAR(120) UNIQUE NOT NULL,
    app_name VARCHAR(180) NOT NULL
);

CREATE TABLE IF NOT EXISTS reviews (
    review_id BIGINT PRIMARY KEY,
    bank_id INTEGER NOT NULL REFERENCES banks(bank_id),
    review_text TEXT NOT NULL,
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    review_date DATE NOT NULL,
    sentiment_label VARCHAR(12) NOT NULL,
    sentiment_score NUMERIC(6,5) NOT NULL,
    identified_theme VARCHAR(120) NOT NULL,
    source VARCHAR(80) NOT NULL
);
"""


def initialize_schema(engine) -> None:
    with engine.begin() as conn:
        conn.execute(text(SCHEMA_SQL))


def upsert_banks(engine, bank_df: pd.DataFrame) -> None:
    with engine.begin() as conn:
        for _, row in bank_df.drop_duplicates(subset=["bank_name"]).iterrows():
            conn.execute(
                text(
                    """
                    INSERT INTO banks (bank_name, app_name)
                    VALUES (:bank_name, :app_name)
                    ON CONFLICT (bank_name) DO UPDATE
                    SET app_name = EXCLUDED.app_name
                    """
                ),
                {"bank_name": row["bank_name"], "app_name": row["app_name"]},
            )


def map_bank_ids(engine) -> Dict[str, int]:
    with engine.begin() as conn:
        rows = conn.execute(text("SELECT bank_id, bank_name FROM banks")).fetchall()
    return {row.bank_name: row.bank_id for row in rows}


def load_reviews(engine, reviews_df: pd.DataFrame) -> None:
    """Insert processed review rows to database."""
    work = reviews_df.copy()
    work["review_date"] = pd.to_datetime(work["date"]).dt.date
    work = work.drop(columns=["date"])
    work.to_sql("reviews", engine, if_exists="append", index=False, method="multi")


VERIFY_SQL = {
    "count_by_bank": """
        SELECT b.bank_name, COUNT(*) AS review_count
        FROM reviews r
        JOIN banks b ON b.bank_id = r.bank_id
        GROUP BY b.bank_name
        ORDER BY review_count DESC
    """,
    "avg_rating_by_bank": """
        SELECT b.bank_name, ROUND(AVG(r.rating)::numeric, 3) AS avg_rating
        FROM reviews r
        JOIN banks b ON b.bank_id = r.bank_id
        GROUP BY b.bank_name
        ORDER BY avg_rating DESC
    """,
    "null_audit": """
        SELECT
            SUM(CASE WHEN review_text IS NULL THEN 1 ELSE 0 END) AS null_review_text,
            SUM(CASE WHEN rating IS NULL THEN 1 ELSE 0 END) AS null_rating,
            SUM(CASE WHEN sentiment_label IS NULL THEN 1 ELSE 0 END) AS null_sentiment_label,
            SUM(CASE WHEN identified_theme IS NULL THEN 1 ELSE 0 END) AS null_identified_theme
        FROM reviews
    """,
}


def run_verification_queries(engine) -> Dict[str, pd.DataFrame]:
    """Return verification query outputs as DataFrames."""
    output = {}
    for name, sql in VERIFY_SQL.items():
        output[name] = pd.read_sql(sql, engine)
    return output


def get_engine():
    return create_engine(build_db_url(), future=True)
