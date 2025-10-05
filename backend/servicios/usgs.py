# backend/services/usgs.py
import requests
from datetime import datetime, timedelta

COMCAT = "https://earthquake.usgs.gov/fdsnws/event/1/query"

def get_recent_earthquakes(lat, lon, km_radius, minmag=5.0, days=365):
    start = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%d")
    params = {
        "format": "geojson", "starttime": start, "minmagnitude": minmag,
        "latitude": lat, "longitude": lon, "maxradiuskm": km_radius
    }
    r = requests.get(COMCAT, params=params)
    r.raise_for_status()
    return r.json()

def get_dem_stats(bbox):
    """
    bbox = (minx, miny, maxx, maxy) en WGS84.
    Nota: Para un hackatón, podemos consultar servicios WCS/ArcGIS
    de USGS 3DEP o usar OpenTopography como atajo.
    Aquí solo devolvemos el bbox; la implementación real recorta y
    calcula min/mean/max con rasterio.
    """
    return {"bbox": bbox, "source": "USGS 3DEP index (placeholder)"}
