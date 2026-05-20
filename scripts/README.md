# Scripts

Task scripts:
- `task1_scrape_preprocess.py`: scrape and clean Play Store reviews.
- `task2_sentiment_theme.py`: sentiment classification and theme tagging.
- `task3_load_postgres.py`: create schema and load processed reviews to PostgreSQL.
- `task4_visualize_insights.py`: build plots and recommendation markdown.
- `run_pipeline.py`: convenience runner for Tasks 1, 2, and 4.

Run an individual task:

```bash
python scripts/task1_scrape_preprocess.py --target-per-bank 400
```
