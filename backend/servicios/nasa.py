# backend/services/nasa.py
import os, requests

NASA_API_KEY = os.getenv("NASA_API_KEY", "DEMO_KEY")  # reemplazar en producción

BASE_NEOWS = "https://api.nasa.gov/neo/rest/v1"
BASE_SENTRY = "https://ssd-api.jpl.nasa.gov/sentry.api"

def get_neows_feed(start_date: str, end_date: str):
    url = f"{BASE_NEOWS}/feed"
    r = requests.get(url, params={"start_date": start_date, "end_date": end_date, "api_key": NASA_API_KEY})
    r.raise_for_status()
    return r.json()

def get_sentry_summary():
    # modo 'S' => tabla resumen
    r = requests.get(BASE_SENTRY, params={"all": 1, "removed": 0})
    r.raise_for_status()
    return r.json()
