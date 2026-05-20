"""Sentiment and thematic analysis helpers."""

from __future__ import annotations

from collections import Counter
from typing import Dict, Iterable, List

import pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from transformers import pipeline

MODEL_NAME = "distilbert-base-uncased-finetuned-sst-2-english"

THEME_RULES = {
    "Account Access Issues": ["login", "password", "pin", "access", "sign", "authenticate"],
    "Transaction Performance": ["transfer", "slow", "delay", "loading", "pending", "transaction"],
    "Reliability & Bugs": ["crash", "error", "bug", "freeze", "stuck", "failed"],
    "Feature Requests": ["fingerprint", "biometric", "budget", "feature", "add", "dark mode"],
    "Customer Support & OTP": ["support", "service", "otp", "help", "response", "customer"],
}


def get_sentiment_pipeline():
    """Create Hugging Face sentiment pipeline."""
    return pipeline("sentiment-analysis", model=MODEL_NAME)


def classify_sentiment(
    reviews: Iterable[str],
    batch_size: int = 32,
    neutral_lower: float = 0.60,
) -> List[dict]:
    """
    Classify sentiment with a neutral band for lower-confidence predictions.

    DistilBERT returns POSITIVE/NEGATIVE only; we map lower confidence scores
    to NEUTRAL to satisfy business reporting requirements.
    """
    clf = get_sentiment_pipeline()
    raw_preds = clf(list(reviews), truncation=True, batch_size=batch_size)

    output: List[dict] = []
    for row in raw_preds:
        label = row["label"].upper()
        score = float(row["score"])
        if score < neutral_lower:
            final_label = "NEUTRAL"
        else:
            final_label = label
        output.append(
            {
                "sentiment_label": final_label,
                "sentiment_score": round(score, 4),
            }
        )
    return output


def extract_keywords(
    texts: Iterable[str],
    max_features: int = 100,
    ngram_range: tuple[int, int] = (1, 2),
) -> List[str]:
    """Return most important keywords using TF-IDF."""
    docs = [str(text) for text in texts if str(text).strip()]
    if not docs:
        return []
    vec = TfidfVectorizer(
        stop_words=list(ENGLISH_STOP_WORDS),
        max_features=max_features,
        ngram_range=ngram_range,
    )
    mat = vec.fit_transform(docs)
    scores = mat.sum(axis=0).A1
    terms = vec.get_feature_names_out()
    ranked = sorted(zip(terms, scores), key=lambda item: item[1], reverse=True)
    return [term for term, _ in ranked]


def map_theme(text: str) -> str:
    """Map a single review into one rule-based business theme."""
    lower = str(text).lower()
    best_theme = "General Feedback"
    best_hits = 0
    for theme, keys in THEME_RULES.items():
        hits = sum(1 for key in keys if key in lower)
        if hits > best_hits:
            best_theme = theme
            best_hits = hits
    return best_theme


def apply_sentiment_and_theme(df: pd.DataFrame) -> pd.DataFrame:
    """Build Task-2 output schema."""
    work = df.copy().reset_index(drop=True)
    work["review_id"] = work.index + 1
    preds = classify_sentiment(work["review"].tolist())
    preds_df = pd.DataFrame(preds)
    work = pd.concat([work, preds_df], axis=1)
    work["identified_theme"] = work["review"].apply(map_theme)
    work = work.rename(columns={"review": "review_text"})
    return work[
        [
            "review_id",
            "review_text",
            "sentiment_label",
            "sentiment_score",
            "identified_theme",
            "rating",
            "date",
            "bank",
            "source",
        ]
    ]


def theme_frequency(df: pd.DataFrame) -> pd.DataFrame:
    """Theme counts by bank."""
    return (
        df.groupby(["bank", "identified_theme"])
        .size()
        .reset_index(name="count")
        .sort_values(["bank", "count"], ascending=[True, False])
    )


def top_terms_by_bank(df: pd.DataFrame, top_n: int = 10) -> Dict[str, List[str]]:
    """Return top TF-IDF terms for each bank."""
    result: Dict[str, List[str]] = {}
    for bank, subset in df.groupby("bank"):
        terms = extract_keywords(subset["review_text"].tolist(), max_features=top_n * 4)
        result[bank] = terms[:top_n]
    return result


def complaint_clusters(df: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    """Simple complaint phrase extraction from negative reviews."""
    negatives = df[df["sentiment_label"] == "NEGATIVE"].copy()
    if negatives.empty:
        return pd.DataFrame(columns=["phrase", "count"])
    text = " ".join(negatives["review_text"].astype(str).str.lower().tolist())
    tokens = [
        tok
        for tok in text.split()
        if tok.isalpha() and tok not in ENGLISH_STOP_WORDS and len(tok) > 2
    ]
    counts = Counter(tokens).most_common(top_n)
    return pd.DataFrame(counts, columns=["phrase", "count"])
