import json
import math
from pathlib import Path


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2-lat1), math.radians(lon2-lon1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*r*math.asin(math.sqrt(a))


def find_restaurants(lat=33.6846, lon=-117.8265, radius_km=12, dataset: str | Path | None = None):
    path = Path(dataset) if dataset else Path(__file__).resolve().parents[2] / "data/restaurants.json"
    restaurants = json.loads(path.read_text())
    results = []
    for place in restaurants:
        distance = haversine_km(lat, lon, place["latitude"], place["longitude"])
        if distance <= radius_km:
            results.append({**place, "distance_km": round(distance, 2), "distance_miles": round(distance * 0.621371, 2)})
    return sorted(results, key=lambda place: place["distance_km"])
