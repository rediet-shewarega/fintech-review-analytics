"""Unit tests for sentiment helpers."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.analyze_sentiment import assign_theme, vader_label
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


def test_vader_positive():
    scores = SentimentIntensityAnalyzer().polarity_scores("I love this app, very fast!")
    label, _ = vader_label(scores)
    assert label == "positive"


def test_theme_login():
    assert assign_theme("Cannot login, OTP not received") == "Account Access Issues"


def test_theme_transfer():
    assert assign_theme("Transfer is very slow and pending") == "Transaction Performance"
