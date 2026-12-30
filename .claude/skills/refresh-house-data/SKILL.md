---
name: refresh-house-data
description: Refresh the local Chicago housing database (county sales, Assessor and Zillow data) or check the last pull. Use when asked to update, download, refresh or verify the house data.
---

# Refresh house data

The data lives in `~/projects/house-data`, outside the repo. Schema: `docs/DATA_SCHEMA.md`.

## Before running
- Check there is at least 20 GB free and that the computer can stay awake.
- Don't start if a pull is already running.

## Run
From the repo root, in the background with no time limit:

    ~/projects/house-data/venv/Scripts/python.exe -I -u scripts/monthly_pull.py ~/projects/house-data

The first run took over 20 minutes to download. Progress is in `house-data/logs/<date>.log`.
If it fails, read the log and rerun the same day so finished files are reused.

## Verify
- The log ends with `FINISHED`. The script has then checked every county file's row count.
- Compare row counts with the previous log and flag any table that shrank.
- Report match rates, latest sale date and latest Zillow month, plus new sales since the last pull.

## Rules
- Refreshes are laptop-only. Don't change the website, and never commit data files.
- Don't download owner or mailing names.
- Ask before adding sources or changing what is stored.
- If a source changes its columns or addresses, stop and say so. The old database stays in place.
