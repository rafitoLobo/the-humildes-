# backend/servicios/noa.py
import requests
from datetime import datetime, timedelta

def get_tsunami_events(lat: float, lon: float, km_radius: float, days: int = 3650):
    start = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%d")
    url = "https://earthquake.usgs.gov/fdsnws/event/1/query"
    params = {
        "format": "geojson",
        "starttime": start,
        "latitude": lat,
        "longitude": lon,
        "maxradiuskm": km_radius,
        "tsunami": 1,
        "orderby": "time",
    }
    try:
        r = requests.get(url, params=params, timeout=15)
        r.raise_for_status()
        feats = r.json().get("features", [])
        events = []
        for f in feats:
            p = f.get("properties", {})
            g = f.get("geometry", {}) or {}
            c = g.get("coordinates", [None, None])
            events.append({
                "time": p.get("time"),
                "mag": p.get("mag"),
                "place": p.get("place"),
                "latitude": c[1],
                "longitude": c[0],
                "url": p.get("url"),
            })
        return {"count": len(events), "events": events[:100], "source": "USGS ComCat (tsunami=1)"}
    except Exception as e:
        return {"count": 0, "events": [], "note": f"Fallback: {e.__class__.__name__}"}
