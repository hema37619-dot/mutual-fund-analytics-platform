"""
Day 1 - Task 4 & 5: Fetch live NAV data from mfapi.in
Bluestock Fintech - Mutual Fund Analytics Platform

Fetches historical NAV data for 6 key schemes and saves each as a raw CSV
into data/raw/. Run this from your project root folder.
"""

import requests
import pandas as pd
import os
import time

# Output folder
RAW_DATA_DIR = os.path.join("data", "raw")
os.makedirs(RAW_DATA_DIR, exist_ok=True)

# Scheme codes to fetch (AMFI codes)
SCHEMES = {
    "125497": "HDFC_Top_100_Direct",
    "119551": "SBI_Bluechip",
    "120503": "ICICI_Bluechip",
    "118632": "Nippon_Large_Cap",
    "119092": "Axis_Bluechip",
    "120841": "Kotak_Bluechip",
}

BASE_URL = "https://api.mfapi.in/mf/{}"


def fetch_scheme_nav(scheme_code: str, scheme_name: str) -> pd.DataFrame | None:
    """Fetch NAV history for one scheme code from mfapi.in"""
    url = BASE_URL.format(scheme_code)
    print(f"Fetching {scheme_name} ({scheme_code}) ...")

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"  FAILED: {e}")
        return None

    payload = response.json()

    if payload.get("status") != "SUCCESS" and "data" not in payload:
        print(f"  WARNING: unexpected response for {scheme_code}")
        return None

    meta = payload.get("meta", {})
    nav_records = payload.get("data", [])

    if not nav_records:
        print(f"  WARNING: no NAV records returned for {scheme_code}")
        return None

    df = pd.DataFrame(nav_records)  # columns: date, nav
    df["scheme_code"] = scheme_code
    df["scheme_name"] = meta.get("scheme_name", scheme_name)
    df["fund_house"] = meta.get("fund_house", "Unknown")
    df["scheme_category"] = meta.get("scheme_category", "Unknown")

    # Basic type cleanup
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

    print(f"  OK: {len(df)} NAV records fetched")
    return df


def main():
    all_dfs = []

    for code, name in SCHEMES.items():
        df = fetch_scheme_nav(code, name)
        if df is not None:
            out_path = os.path.join(RAW_DATA_DIR, f"nav_{code}_{name}.csv")
            df.to_csv(out_path, index=False)
            print(f"  Saved -> {out_path}")
            all_dfs.append(df)
        time.sleep(0.5)  # be polite to the free API

    # Also save one combined file - useful for later ETL step
    if all_dfs:
        combined = pd.concat(all_dfs, ignore_index=True)
        combined_path = os.path.join(RAW_DATA_DIR, "nav_history_combined.csv")
        combined.to_csv(combined_path, index=False)
        print(f"\nCombined file saved -> {combined_path}")
        print(f"Total rows: {len(combined)}")
        print(f"Schemes fetched: {combined['scheme_code'].nunique()} / {len(SCHEMES)}")
    else:
        print("\nNo data fetched - check your internet connection or the API status.")


if __name__ == "__main__":
    main()