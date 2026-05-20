"""Task 3: load processed reviews into PostgreSQL."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

import pandas as pd
from sqlalchemy.exc import OperationalError

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.bank_apps import BANK_APPS
from src.database import (
    get_engine,
    initialize_schema,
    load_reviews,
    map_bank_ids,
    run_verification_queries,
    upsert_banks,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--in-csv", type=Path, default=Path("data/raw/reviews_scored.csv"))
    parser.add_argument("--out-verify", type=Path, default=Path("data/raw/db_verification.txt"))
    return parser.parse_args()


def main():
    args = parse_args()
    args.out_verify.parent.mkdir(parents=True, exist_ok=True)
    scored = pd.read_csv(args.in_csv)
    engine = get_engine()
    try:
        initialize_schema(engine)
    except OperationalError as exc:
        raise RuntimeError(
            "Could not connect to PostgreSQL. Start your server and set PGHOST/PGPORT/"
            "PGUSER/PGPASSWORD/PGDATABASE, then rerun this script."
        ) from exc

    banks_df = pd.DataFrame(
        [
            {"bank_name": meta["bank_name"], "app_name": meta["app_name"]}
            for meta in BANK_APPS.values()
        ]
    )
    upsert_banks(engine, banks_df)
    name_to_id = map_bank_ids(engine)

    ready = scored.copy()
    ready["bank_id"] = ready["bank"].map(name_to_id)
    ready = ready.drop(columns=["bank"])
    ready = ready.dropna(subset=["bank_id"])
    ready["bank_id"] = ready["bank_id"].astype(int)
    load_reviews(engine, ready)

    checks = run_verification_queries(engine)
    with open(args.out_verify, "w", encoding="utf-8") as fh:
        for title, frame in checks.items():
            fh.write(f"[{title}]\n")
            fh.write(frame.to_string(index=False))
            fh.write("\n\n")

    print(f"Inserted {len(ready)} rows into database.")
    print(f"Verification report: {args.out_verify}")


if __name__ == "__main__":
    main()
