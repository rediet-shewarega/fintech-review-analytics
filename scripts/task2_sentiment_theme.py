"""Task 2: sentiment and thematic analysis."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.sentiment_theme import (
    apply_sentiment_and_theme,
    complaint_clusters,
    top_terms_by_bank,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--in-csv", type=Path, default=Path("data/raw/reviews_clean.csv"))
    parser.add_argument("--out-csv", type=Path, default=Path("data/raw/reviews_scored.csv"))
    parser.add_argument("--out-complaints", type=Path, default=Path("data/raw/complaint_clusters.csv"))
    return parser.parse_args()


def main():
    args = parse_args()
    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(args.in_csv)
    scored = apply_sentiment_and_theme(df)
    scored.to_csv(args.out_csv, index=False)

    complaints = complaint_clusters(scored, top_n=30)
    complaints.to_csv(args.out_complaints, index=False)

    top_terms = top_terms_by_bank(scored, top_n=10)
    print("Top terms by bank:")
    for bank, terms in top_terms.items():
        print(f"- {bank}: {', '.join(terms)}")

    print(f"\nSaved scored reviews: {args.out_csv}")
    print(f"Saved complaint clusters: {args.out_complaints}")


if __name__ == "__main__":
    main()
