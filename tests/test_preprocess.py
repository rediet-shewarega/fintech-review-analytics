"""Unit tests for preprocessing pipeline."""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.preprocess_reviews import preprocess


def test_preprocess_dedup_and_columns():
    raw = pd.DataFrame(
        {
            "review": ["Great app", "Great app", None, "Slow transfer"],
            "rating": [5, 5, 4, 2],
            "date": ["2024-01-01", "2024-01-01", "2024-02-01", "2024-03-01"],
            "bank": ["CBE", "CBE", "BOA", "CBE"],
            "source": ["Google Play"] * 4,
            "review_id_play": ["a", "a", "b", "c"],
        }
    )
    clean, stats = preprocess(raw)
    assert len(clean) == 2
    assert list(clean.columns) == [
        "review_id",
        "review",
        "rating",
        "date",
        "bank",
        "source",
    ]
    assert stats["output_rows"] == 2


def test_preprocess_date_format():
    raw = pd.DataFrame(
        {
            "review": ["ok"],
            "rating": [3],
            "date": ["2023-06-15T12:00:00Z"],
            "bank": ["Dashen Bank"],
            "source": ["Google Play"],
        }
    )
    clean, _ = preprocess(raw)
    assert clean.iloc[0]["date"] == "2023-06-15"
