from pathlib import Path
from .config import load_config
from .document_loader import load_document
from .constraint_extractor import extract_constraints
from .restaurant_finder import find_restaurants
from .recommendation_engine import recommend, evaluate_build_your_own


def run_demo(document_path: str | Path, latitude=33.6846, longitude=-117.8265, radius_km=12):
    text, metadata = load_document(document_path)
    config = load_config()
    profile = extract_constraints(text, config.get("retrieval") if config.get("llm", {}).get("enabled") else None)
    places = find_restaurants(latitude, longitude, radius_km)
    for place in places:
        place["recommendations"] = recommend(place.get("menu_items", []), profile)
        place["build_your_own_options"] = evaluate_build_your_own(place.get("build_your_own", []), profile)
    return {"document": metadata, "profile": profile, "restaurants": places}
