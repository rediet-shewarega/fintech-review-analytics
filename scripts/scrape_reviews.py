"""
Scrape Google Play Store reviews for Ethiopian bank mobile apps.

Usage:
    python scripts/scrape_reviews.py
    python scripts/scrape_reviews.py --min-per-bank 400
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from google_play_scraper import Sort, reviews
from google_play_scraper.exceptions import NotFoundError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import BANK_APPS, MIN_REVIEWS_PER_BANK, SCRAPE_COUNTRY, SCRAPE_LANG, SOURCE


def fetch_reviews(package_id: str, target: int) -> list[dict]:
    """Paginate until `target` reviews or no continuation token."""
    collected: list[dict] = []
    token = None

    while len(collected) < target:
        batch_size = min(200, target - len(collected))
        batch, token = reviews(
            package_id,
            lang=SCRAPE_LANG,
            country=SCRAPE_COUNTRY,
            sort=Sort.NEWEST,
            count=batch_size,
            continuation_token=token,
        )
        if not batch:
            break
        collected.extend(batch)
        if token is None:
            break
        time.sleep(0.5)

    return collected[:target]


def scrape_all(min_per_bank: int) -> pd.DataFrame:
    rows: list[dict] = []

    for app in BANK_APPS:
        print(f"Scraping {app.bank_name} ({app.package_id})...")
        try:
            raw = fetch_reviews(app.package_id, min_per_bank)
        except NotFoundError as exc:
            raise SystemExit(f"App not found: {app.package_id}") from exc

        print(f"  -> {len(raw)} reviews")
        for r in raw:
            rows.append(
                {
                    "review": r.get("content") or "",
                    "rating": r.get("score"),
                    "date": r.get("at"),
                    "bank": app.bank_name,
                    "app_name": app.app_name,
                    "bank_code": app.bank_code,
                    "source": SOURCE,
                    "review_id_play": r.get("reviewId"),
                    "user_name": r.get("userName"),
                }
            )

    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape Play Store bank reviews")
    parser.add_argument(
        "--min-per-bank",
        type=int,
        default=MIN_REVIEWS_PER_BANK,
        help="Minimum reviews per bank",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "data" / "raw",
        help="Directory for raw JSON and combined CSV",
    )
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    df = scrape_all(args.min_per_bank)

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    raw_json = args.output_dir / f"play_reviews_raw_{stamp}.json"
    raw_json.write_text(df.to_json(orient="records", date_format="iso"), encoding="utf-8")

    out_csv = args.output_dir / "play_reviews_raw.csv"
    df.to_csv(out_csv, index=False)

    meta = {
        "scraped_at_utc": datetime.now(timezone.utc).isoformat(),
        "min_per_bank": args.min_per_bank,
        "country": SCRAPE_COUNTRY,
        "lang": SCRAPE_LANG,
        "counts": df.groupby("bank_code").size().to_dict(),
        "total": len(df),
    }
    (args.output_dir / "scrape_metadata.json").write_text(
        json.dumps(meta, indent=2), encoding="utf-8"
    )

    print(f"\nSaved {len(df)} rows -> {out_csv}")
    print("Per bank:", meta["counts"])


if __name__ == "__main__":
    main()
