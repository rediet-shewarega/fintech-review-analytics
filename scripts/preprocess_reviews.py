"""
Clean scraped Play Store reviews into analysis-ready CSV.

Output columns: review, rating, date, bank, source
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import SOURCE


REQUIRED_OUT_COLS = ["review", "rating", "date", "bank", "source"]


def preprocess(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Deduplicate, drop invalid rows, normalize dates."""
    stats: dict = {"input_rows": len(df)}

    if "review_id_play" in df.columns:
        before = len(df)
        df = df.drop_duplicates(subset=["review_id_play"])
        stats["duplicates_removed"] = before - len(df)
    else:
        before = len(df)
        df = df.drop_duplicates(subset=["review", "date", "bank", "rating"])
        stats["duplicates_removed"] = before - len(df)

    missing_text = df["review"].isna() | (df["review"].astype(str).str.strip() == "")
    missing_rating = df["rating"].isna()
    stats["dropped_missing_text"] = int(missing_text.sum())
    stats["dropped_missing_rating"] = int(missing_rating.sum())
    df = df.loc[~(missing_text | missing_rating)].copy()

    df["rating"] = pd.to_numeric(df["rating"], errors="coerce").astype(int)
    df = df[df["rating"].between(1, 5)]

    df["date"] = pd.to_datetime(df["date"], errors="coerce", utc=True)
    df = df.dropna(subset=["date"])
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")

    df["review"] = df["review"].astype(str).str.strip()
    df["bank"] = df["bank"].astype(str).str.strip()
    df["source"] = SOURCE

    if "review_id" not in df.columns:
        df.insert(0, "review_id", range(1, len(df) + 1))

    out = df[["review_id"] + REQUIRED_OUT_COLS].copy()
    stats["output_rows"] = len(out)
    stats["missing_pct"] = round(
        100 * (1 - len(out) / max(stats["input_rows"], 1)), 2
    )
    return out, stats


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        type=Path,
        default=ROOT / "data" / "raw" / "play_reviews_raw.csv",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "data" / "processed" / "reviews_clean.csv",
    )
    args = parser.parse_args()

    if not args.input.exists():
        raise SystemExit(f"Input not found: {args.input}. Run scrape_reviews.py first.")

    df = pd.read_csv(args.input)
    clean, stats = preprocess(df)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(args.output, index=False)

    print(f"Cleaned {stats['input_rows']} -> {stats['output_rows']} rows")
    print(f"Duplicates removed: {stats.get('duplicates_removed', 0)}")
    print(f"Missing data rate: {stats['missing_pct']}%")
    print(f"Saved -> {args.output}")


if __name__ == "__main__":
    main()
