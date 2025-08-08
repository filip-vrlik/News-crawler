# BESS Top 5 (Europe)

Simple FastAPI app that crawls news feeds and lists the top 5 stories about grid-scale BESS in Europe.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/

## How it works

- Sources are defined in `scripts/sources.json`.
- On startup and on demand (`POST /refresh`) the app pulls RSS items, fetches article pages for a short summary, tags likely countries, and ranks by:
  - relevance to BESS
  - recency (72h half-life)
  - simple source weight

The top 5 items in the last 14 days are shown on `/` and `/top5`.

## Scheduling

For production use, run a periodic refresh every 30–60 minutes. Two options:

- Cron
  ```cron
  */45 * * * * cd /path/to/app && source .venv/bin/activate && python -c "import asyncio; from app.crawler import collect_once; asyncio.run(collect_once())"
  ```

- Call the refresh endpoint from a job runner (GitHub Actions, Render cron, etc.).

## Notes

- Respect robots.txt and site terms.
- Feeds first, scraping second. The code only fetches HTML to create a short summary.
- You can tune keywords, country lists, and source weights in `app/ranking.py`.
