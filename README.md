# Financial Monitor

A lightweight Python utility that periodically fetches, parses, and stores public companies' SEC filings (10‑K reports). It is designed to be extended over time to add richer analysis, storage back‑ends, and alerting.

## Quick start
```bash
# Install dependencies
pip install -r requirements.txt
# Run once
python3 monitor.py
```

## How it works
1. Reads a list of company CIK identifiers from `config.json`.
2. Calls the SEC EDGAR API to discover the latest 10‑K filing for each CIK.
3. Downloads the filing (HTML or TXT) and saves a minimal record (date, accession, URL) in `reports.json`.
4. Subsequent runs skip filings that are already stored.

The script is scheduled via OpenClaw cron to run daily.
