"""Task 4: generate insights plots and recommendation summary."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--in-csv", type=Path, default=Path("data/raw/reviews_scored.csv"))
    parser.add_argument("--out-dir", type=Path, default=Path("data/raw/plots"))
    parser.add_argument(
        "--out-recommendations",
        type=Path,
        default=Path("data/raw/bank_recommendations.md"),
    )
    return parser.parse_args()


def plot_sentiment_distribution(df: pd.DataFrame, out_dir: Path):
    sentiment_counts = (
        df.groupby(["bank", "sentiment_label"]).size().reset_index(name="count")
    )
    plt.figure(figsize=(10, 6))
    sns.barplot(data=sentiment_counts, x="bank", y="count", hue="sentiment_label")
    plt.title("Sentiment Distribution by Bank")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.savefig(out_dir / "sentiment_distribution_by_bank.png", dpi=150)
    plt.close()


def plot_rating_distribution(df: pd.DataFrame, out_dir: Path):
    plt.figure(figsize=(10, 6))
    sns.countplot(data=df, x="rating", hue="bank")
    plt.title("Rating Distribution by Bank")
    plt.tight_layout()
    plt.savefig(out_dir / "rating_distribution_by_bank.png", dpi=150)
    plt.close()


def plot_theme_frequency(df: pd.DataFrame, out_dir: Path):
    top = (
        df.groupby(["bank", "identified_theme"])
        .size()
        .reset_index(name="count")
        .sort_values(["bank", "count"], ascending=[True, False])
    )
    plt.figure(figsize=(12, 6))
    sns.barplot(data=top, x="count", y="identified_theme", hue="bank")
    plt.title("Theme Frequency by Bank")
    plt.tight_layout()
    plt.savefig(out_dir / "theme_frequency_by_bank.png", dpi=150)
    plt.close()


def plot_sentiment_trend(df: pd.DataFrame, out_dir: Path):
    score_map = {"NEGATIVE": -1, "NEUTRAL": 0, "POSITIVE": 1}
    trend = df.copy()
    trend["date"] = pd.to_datetime(trend["date"])
    trend["sentiment_num"] = trend["sentiment_label"].map(score_map)
    daily = trend.groupby(["date", "bank"])["sentiment_num"].mean().reset_index()
    plt.figure(figsize=(12, 6))
    sns.lineplot(data=daily, x="date", y="sentiment_num", hue="bank")
    plt.title("Average Sentiment Trend Over Time")
    plt.tight_layout()
    plt.savefig(out_dir / "sentiment_trend_over_time.png", dpi=150)
    plt.close()


def build_recommendations(df: pd.DataFrame) -> str:
    lines = ["# Bank-specific Product Recommendations", ""]
    for bank, group in df.groupby("bank"):
        top_neg = (
            group[group["sentiment_label"] == "NEGATIVE"]["identified_theme"]
            .value_counts()
            .head(2)
            .index.tolist()
        )
        top_pos = (
            group[group["sentiment_label"] == "POSITIVE"]["identified_theme"]
            .value_counts()
            .head(2)
            .index.tolist()
        )
        lines.extend(
            [
                f"## {bank}",
                f"- Satisfaction drivers: {', '.join(top_pos) if top_pos else 'N/A'}",
                f"- Pain points: {', '.join(top_neg) if top_neg else 'N/A'}",
                "- Recommendation 1: Prioritize fixes in the top negative themes with weekly defect tracking.",
                "- Recommendation 2: Promote and expand capabilities tied to positive themes to increase retention.",
                "",
            ]
        )
    lines.extend(
        [
            "## Ethical Considerations",
            "- Review data may overrepresent negative experiences (negativity bias).",
            "- App store reviewers may not represent all customer segments (sampling bias).",
        ]
    )
    return "\n".join(lines)


def main():
    args = parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.out_recommendations.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(args.in_csv)
    plot_sentiment_distribution(df, args.out_dir)
    plot_rating_distribution(df, args.out_dir)
    plot_theme_frequency(df, args.out_dir)
    plot_sentiment_trend(df, args.out_dir)

    report_text = build_recommendations(df)
    args.out_recommendations.write_text(report_text, encoding="utf-8")

    print(f"Saved plots in: {args.out_dir}")
    print(f"Saved recommendations to: {args.out_recommendations}")


if __name__ == "__main__":
    main()
