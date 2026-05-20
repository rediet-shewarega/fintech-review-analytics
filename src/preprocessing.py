"""Data collection and preprocessing utilities."""

from __future__ import annotations

import logging
import socket
from dataclasses import dataclass
from typing import Dict, Iterable, List

import pandas as pd
from google_play_scraper import Sort, reviews

from src.bank_apps import SOURCE_NAME

LOGGER = logging.getLogger(__name__)
socket.setdefaulttimeout(20)


@dataclass
class ScrapeResult:
    bank: str
    requested_count: int
    fetched_count: int
    dropped_missing: int
    dropped_duplicates: int


def scrape_reviews_for_bank(
    app_id: str,
    bank_label: str,
    target_count: int = 400,
    lang: str = "en",
    country: str = "et",
) -> pd.DataFrame:
    """Scrape reviews for a single app and return a normalized DataFrame."""
    all_rows: List[dict] = []
    continuation_token = None

    while len(all_rows) < target_count:
        try:
            chunk, continuation_token = reviews(
                app_id,
                lang=lang,
                country=country,
                sort=Sort.NEWEST,
                count=min(200, target_count - len(all_rows)),
                continuation_token=continuation_token,
            )
        except Exception as exc:
            LOGGER.warning("Scrape failed for %s (%s): %s", bank_label, app_id, exc)
            break
        if not chunk:
            break
        all_rows.extend(chunk)
        if continuation_token is None:
            break

    df = pd.DataFrame(all_rows)
    if df.empty:
        return pd.DataFrame(columns=["review", "rating", "date", "bank", "source"])

    out = pd.DataFrame(
        {
            "review": df.get("content", pd.Series(dtype=str)),
            "rating": df.get("score", pd.Series(dtype=float)),
            "date": df.get("at", pd.Series(dtype="datetime64[ns]")),
            "bank": bank_label,
            "source": SOURCE_NAME,
        }
    )
    return out


def clean_reviews(df: pd.DataFrame) -> tuple[pd.DataFrame, Dict[str, int]]:
    """Drop invalid rows, dedupe review text, and normalize date format."""
    stats = {"dropped_missing": 0, "dropped_duplicates": 0}
    if df.empty:
        return df.copy(), stats

    work = df.copy()
    missing_mask = work["review"].isna() | work["rating"].isna()
    stats["dropped_missing"] = int(missing_mask.sum())
    work = work.loc[~missing_mask].copy()

    before_dedup = len(work)
    work["review"] = work["review"].astype(str).str.strip()
    work = work[work["review"] != ""]
    work = work.drop_duplicates(subset=["review", "bank"], keep="first")
    stats["dropped_duplicates"] = before_dedup - len(work)

    work["rating"] = pd.to_numeric(work["rating"], errors="coerce")
    work = work.dropna(subset=["rating"])
    work["rating"] = work["rating"].astype(int)

    work["date"] = pd.to_datetime(work["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    work = work.dropna(subset=["date"])

    return work[["review", "rating", "date", "bank", "source"]].reset_index(drop=True), stats


def scrape_all_banks(
    apps: Dict[str, dict],
    target_per_bank: int = 400,
) -> tuple[pd.DataFrame, List[ScrapeResult]]:
    """Scrape and clean all banks defined in BANK_APPS."""
    all_frames: List[pd.DataFrame] = []
    logs: List[ScrapeResult] = []

    for short_name, meta in apps.items():
        raw = scrape_reviews_for_bank(
            app_id=meta["app_id"],
            bank_label=meta["bank_name"],
            target_count=target_per_bank,
        )
        cleaned, stats = clean_reviews(raw)
        all_frames.append(cleaned)
        logs.append(
            ScrapeResult(
                bank=short_name,
                requested_count=target_per_bank,
                fetched_count=len(cleaned),
                dropped_missing=stats["dropped_missing"],
                dropped_duplicates=stats["dropped_duplicates"],
            )
        )
        LOGGER.info("%s: cleaned %s reviews", short_name, len(cleaned))

    if not all_frames:
        return pd.DataFrame(columns=["review", "rating", "date", "bank", "source"]), logs
    return pd.concat(all_frames, ignore_index=True), logs


def scrape_log_to_dataframe(log_rows: Iterable[ScrapeResult]) -> pd.DataFrame:
    """Convert scrape log dataclasses into a DataFrame."""
    return pd.DataFrame([row.__dict__ for row in log_rows])
