import pandas as pd

from src.preprocessing import clean_reviews


def test_clean_reviews_drops_missing_and_duplicates():
    raw = pd.DataFrame(
        {
            "review": ["Great app", "Great app", None, "  ", "Works"],
            "rating": [5, 5, 4, 2, None],
            "date": ["2026-05-01", "2026-05-01", "2026-05-02", "2026-05-03", "2026-05-04"],
            "bank": ["A", "A", "A", "A", "A"],
            "source": ["Google Play"] * 5,
        }
    )

    cleaned, stats = clean_reviews(raw)

    assert len(cleaned) == 1
    assert cleaned.iloc[0]["review"] == "Great app"
    assert stats["dropped_missing"] >= 2
