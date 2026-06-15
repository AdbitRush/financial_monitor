#!/usr/bin/env python3
"""Simple financial monitor that fetches latest 10‑K filings from SEC EDGAR.
This is a scaffold – further parsing and analysis can be added later.
"""
import json, os, sys, time
import requests
from bs4 import BeautifulSoup

CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'config.json')
REPORTS_PATH = os.path.join(os.path.dirname(__file__), 'reports.json')

def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)

def load_reports():
    if not os.path.exists(REPORTS_PATH):
        return []
    with open(REPORTS_PATH) as f:
        return json.load(f)

def save_reports(data):
    with open(REPORTS_PATH, 'w') as f:
        json.dump(data, f, indent=2)

def get_latest_10k(cik):
    # SEC EDGAR API for filings list (JSON)
    url = f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json"
    headers = {"User-Agent": "OpenClawFinancialMonitor/1.0"}
    resp = requests.get(url, headers=headers, timeout=15)
    if resp.status_code != 200:
        return None
    data = resp.json()
    filings = data.get('filings', {}).get('recent', {})
    # Find indexes where form type is 10-K
    form_types = filings.get('form', [])
    accession_numbers = filings.get('accessionNumber', [])
    filing_dates = filings.get('filingDate', [])
    for i, ftype in enumerate(form_types):
        if ftype.upper() == '10-K':
            # Return most recent (first occurrence is newest)
            return {
                'cik': cik,
                'accession': accession_numbers[i],
                'date': filing_dates[i]
            }
    return None

def build_filing_url(accession):
    # Transform accession number to SEC filing URL (HTML)
    acc = accession.replace('-', '')
    return f"https://www.sec.gov/Archives/edgar/data/{acc[:10]}/{acc}/index.html"

def main():
    cfg = load_config()
    existing = load_reports()
    existing_keys = {(r['cik'], r['accession']) for r in existing}
    new_entries = []
    for comp in cfg.get('companies', []):
        cik = comp.get('cik')
        info = get_latest_10k(cik)
        if not info:
            continue
        key = (cik, info['accession'])
        if key in existing_keys:
            continue
        info['name'] = comp.get('name')
        info['url'] = build_filing_url(info['accession'])
        new_entries.append(info)
    if new_entries:
        all_reports = existing + new_entries
        save_reports(all_reports)
        print(f"Fetched {len(new_entries)} new 10‑K filings.")
    else:
        print("No new filings.")

if __name__ == '__main__':
    main()
