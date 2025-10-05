# backend/utils/geo.py
import math

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0088
    dlat = math.radians(lat2-lat1)
    dlon = math.radians(lon2-lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2
    return 2*R*math.asin(math.sqrt(a))

def bbox_from_point_km(lat, lon, km):
    # bbox aproximado asumiendo ~111km/deg
    ddeg = km / 111.0
    return (lon - ddeg, lat - ddeg, lon + ddeg, lat + ddeg)
