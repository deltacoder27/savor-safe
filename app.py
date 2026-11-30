"""CLI entry point for the functional local demo. UI can be layered on later."""
import argparse
import json
from dataclasses import asdict
from pathlib import Path
from src.healthy_options.pipeline import run_demo


def main():
    parser = argparse.ArgumentParser(description="Savor Safe local demo")
    parser.add_argument("document", help="PDF, DOCX, or TXT restrictions document")
    parser.add_argument("--radius-km", type=float, default=12)
    parser.add_argument("--lat", type=float, default=33.6846)
    parser.add_argument("--lon", type=float, default=-117.8265)
    args = parser.parse_args()
    result = run_demo(args.document, args.lat, args.lon, args.radius_km)
    print(json.dumps({"document": result["document"], "profile": result["profile"].to_dict(), "restaurants": [{**{k:v for k,v in p.items() if k != "recommendations"}, "recommendations": [{"item": i, "evaluation": asdict(e)} for i,e in p["recommendations"]]} for p in result["restaurants"]]}, indent=2))


if __name__ == "__main__":
    main()
