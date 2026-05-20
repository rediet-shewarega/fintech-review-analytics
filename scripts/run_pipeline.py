"""Convenience runner for Tasks 1-4."""

from __future__ import annotations

import subprocess
import sys


def run_step(cmd: list[str]):
    print(f"Running: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)


def main():
    run_step([sys.executable, "scripts/task1_scrape_preprocess.py"])
    run_step([sys.executable, "scripts/task2_sentiment_theme.py"])
    run_step([sys.executable, "scripts/task4_visualize_insights.py"])
    print("Task 3 requires PostgreSQL; run scripts/task3_load_postgres.py after DB setup.")


if __name__ == "__main__":
    main()
