"""
Task 4: Generate stakeholder visualizations from analyzed reviews.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Figures saved outside the repo (sibling folder for submissions)
FIG_DIR = ROOT.parent / "fintech-week2-reports" / "figures"


def plot_sentiment_by_bank(df: pd.DataFrame, out: Path) -> None:
    counts = (
        df.groupby(["bank", "sentiment_label"])
        .size()
        .reset_index(name="count")
    )
    pivot = counts.pivot(index="bank", columns="sentiment_label", values="count").fillna(0)
    pivot.plot(kind="bar", stacked=True, figsize=(10, 6), colormap="Set2")
    plt.title("Sentiment distribution by bank")
    plt.ylabel("Number of reviews")
    plt.xlabel("Bank")
    plt.legend(title="Sentiment")
    plt.tight_layout()
    plt.savefig(out, dpi=150)
    plt.close()


def plot_rating_distribution(df: pd.DataFrame, out: Path) -> None:
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df, x="bank", y="rating", palette="pastel")
    plt.title("Star rating distribution per bank")
    plt.ylabel("Rating (1–5)")
    plt.xlabel("Bank")
    plt.tight_layout()
    plt.savefig(out, dpi=150)
    plt.close()


def plot_theme_frequency(df: pd.DataFrame, out: Path) -> None:
    top = (
        df.groupby(["bank", "identified_theme"])
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )
    # top 5 themes per bank for readability
    frames = []
    for bank in df["bank"].unique():
        sub = top[top["bank"] == bank].head(5)
        frames.append(sub)
    plot_df = pd.concat(frames)

    plt.figure(figsize=(12, 7))
    sns.barplot(data=plot_df, y="identified_theme", x="count", hue="bank")
    plt.title("Top identified themes per bank")
    plt.xlabel("Review count")
    plt.tight_layout()
    plt.savefig(out, dpi=150)
    plt.close()


def plot_sentiment_trend(df: pd.DataFrame, out: Path) -> None:
    d = df.copy()
    d["date"] = pd.to_datetime(d["date"])
    monthly = (
        d.groupby([pd.Grouper(key="date", freq="ME"), "bank"])["sentiment_score"]
        .mean()
        .reset_index()
    )
    plt.figure(figsize=(11, 6))
    for bank in monthly["bank"].unique():
        sub = monthly[monthly["bank"] == bank]
        plt.plot(sub["date"], sub["sentiment_score"], marker="o", label=bank)
    plt.axhline(0, color="gray", linestyle="--", linewidth=0.8)
    plt.title("Average sentiment score over time (monthly)")
    plt.ylabel("Mean VADER compound score")
    plt.xlabel("Month")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out, dpi=150)
    plt.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        type=Path,
        default=ROOT / "data" / "processed" / "reviews_analyzed.csv",
    )
    args = parser.parse_args()

    if not args.input.exists():
        raise SystemExit(f"Missing {args.input}")

    df = pd.read_csv(args.input)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    plot_sentiment_by_bank(df, FIG_DIR / "sentiment_by_bank.png")
    plot_rating_distribution(df, FIG_DIR / "rating_by_bank.png")
    plot_theme_frequency(df, FIG_DIR / "themes_by_bank.png")
    plot_sentiment_trend(df, FIG_DIR / "sentiment_trend.png")

    print(f"Saved figures to {FIG_DIR}/")


if __name__ == "__main__":
    main()
