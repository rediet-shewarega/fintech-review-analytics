import pandas as pd

from src.sentiment_theme import map_theme, theme_frequency


def test_map_theme_login_issue():
    review = "I cannot login and the app shows authentication error every day."
    assert map_theme(review) == "Account Access Issues"


def test_theme_frequency_shape():
    df = pd.DataFrame(
        {
            "bank": ["A", "A", "B"],
            "identified_theme": ["Account Access Issues", "Account Access Issues", "Feature Requests"],
        }
    )
    out = theme_frequency(df)
    assert {"bank", "identified_theme", "count"}.issubset(out.columns)
    assert out["count"].sum() == 3
