"""Task 1: scrape and preprocess Google Play reviews."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.bank_apps import BANK_APPS
from src.preprocessing import scrape_all_banks, scrape_log_to_dataframe

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
LOGGER = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target-per-bank", type=int, default=400)
    parser.add_argument("--out-csv", type=Path, default=Path("data/raw/reviews_clean.csv"))
    parser.add_argument("--out-log", type=Path, default=Path("data/raw/scrape_log.csv"))
    return parser.parse_args()


def main():
    args = parse_args()
    args.out_csv.parent.mkdir(parents=True, exist_ok=True)

    df, logs = scrape_all_banks(BANK_APPS, target_per_bank=args.target_per_bank)
    if df.empty:
        raise RuntimeError("No reviews collected. Check app IDs, internet, or scrape constraints.")

    df.to_csv(args.out_csv, index=False)
    scrape_log_to_dataframe(logs).to_csv(args.out_log, index=False)

    summary = (
        df.groupby("bank")
        .agg(reviews=("review", "count"), avg_rating=("rating", "mean"))
        .reset_index()
        .sort_values("reviews", ascending=False)
    )
    LOGGER.info("Saved clean dataset to %s", args.out_csv)
    LOGGER.info("Saved scrape log to %s", args.out_log)
    LOGGER.info("Summary:\n%s", summary.to_string(index=False))


if __name__ == "__main__":
    main()
