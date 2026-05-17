"""
Sentiment classification and keyword-based theme tagging.

Uses VADER for speed (interim-friendly). Optional: --use-transformer for DistilBERT.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Business themes mapped from common fintech review language
THEME_KEYWORDS: dict[str, list[str]] = {
    "Account Access Issues": [
        "login",
        "log in",
        "password",
        "otp",
        "pin",
        "locked",
        "verify",
        "authentication",
    ],
    "Transaction Performance": [
        "slow",
        "transfer",
        "transaction",
        "loading",
        "delay",
        "pending",
        "failed",
        "timeout",
    ],
    "UI & Design": ["ui", "interface", "design", "screen", "layout", "easy", "simple"],
    "Customer Support": ["support", "service", "call", "help", "agent", "branch"],
    "Feature Requests": [
        "feature",
        "add",
        "need",
        "wish",
        "fingerprint",
        "budget",
        "update",
    ],
}


def vader_label(scores: dict) -> tuple[str, float]:
    compound = scores["compound"]
    if compound >= 0.05:
        return "positive", compound
    if compound <= -0.05:
        return "negative", compound
    return "neutral", compound


def assign_theme(text: str) -> str:
    lower = text.lower()
    for theme, keywords in THEME_KEYWORDS.items():
        if any(kw in lower for kw in keywords):
            return theme
    return "General Experience"


def extract_top_keywords(texts: list[str], top_n: int = 15) -> list[str]:
    if not texts:
        return []
    vec = TfidfVectorizer(
        max_features=5000,
        stop_words="english",
        ngram_range=(1, 2),
        min_df=2,
    )
    try:
        matrix = vec.fit_transform(texts)
    except ValueError:
        return []
    scores = matrix.sum(axis=0).A1
    terms = vec.get_feature_names_out()
    ranked = sorted(zip(terms, scores), key=lambda x: x[1], reverse=True)
    return [t for t, _ in ranked[:top_n]]


def run_transformer_sentiment(texts: list[str]) -> list[tuple[str, float]]:
    from transformers import pipeline

    clf = pipeline(
        "sentiment-analysis",
        model="distilbert-base-uncased-finetuned-sst-2-english",
        truncation=True,
    )
    results = []
    for text in texts:
        out = clf(text[:512])[0]
        label = out["label"].lower()
        score = float(out["score"])
        if label == "positive":
            results.append(("positive", score))
        else:
            results.append(("negative", score))
    return results


def analyze(df: pd.DataFrame, use_transformer: bool = False) -> pd.DataFrame:
    analyzer = SentimentIntensityAnalyzer()
    out = df.copy()

    if use_transformer:
        labels = run_transformer_sentiment(out["review"].tolist())
        out["sentiment_label"] = [x[0] for x in labels]
        out["sentiment_score"] = [x[1] for x in labels]
    else:
        labels_scores = [
            vader_label(analyzer.polarity_scores(str(t))) for t in out["review"]
        ]
        out["sentiment_label"] = [x[0] for x in labels_scores]
        out["sentiment_score"] = [x[1] for x in labels_scores]

    out["identified_theme"] = out["review"].map(assign_theme)
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        type=Path,
        default=ROOT / "data" / "processed" / "reviews_clean.csv",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "data" / "processed" / "reviews_analyzed.csv",
    )
    parser.add_argument("--use-transformer", action="store_true")
    args = parser.parse_args()

    if not args.input.exists():
        raise SystemExit(f"Missing {args.input}. Run preprocess_reviews.py first.")

    df = pd.read_csv(args.input)
    result = analyze(df, use_transformer=args.use_transformer)

    cols = [
        "review_id",
        "review",
        "rating",
        "date",
        "bank",
        "source",
        "sentiment_label",
        "sentiment_score",
        "identified_theme",
    ]
    result = result[cols]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False)

    print(f"Analyzed {len(result)} reviews -> {args.output}")
    print("\nSentiment by bank:")
    print(
        result.groupby(["bank", "sentiment_label"])
        .size()
        .unstack(fill_value=0)
    )


if __name__ == "__main__":
    main()
