from pathlib import Path
import os

try:
    import yaml
except ImportError:  # Optional dependency; demo can run with defaults.
    yaml = None


DEFAULTS = {
    "app": {"demo_location": "Irvine, California", "default_latitude": 33.6846, "default_longitude": -117.8265},
    "llm": {"provider": "ollama", "model": "llama3.1", "temperature": 0, "base_url": "http://localhost:11434", "enabled": False},
    "retrieval": {"chunk_size": 900, "chunk_overlap": 150, "top_k": 6},
}


def load_config(path: str | Path = "config.yaml") -> dict:
    config = DEFAULTS.copy()
    config = {key: value.copy() if isinstance(value, dict) else value for key, value in config.items()}
    if yaml and Path(path).exists():
        loaded = yaml.safe_load(Path(path).read_text()) or {}
        for section, values in loaded.items():
            if isinstance(values, dict):
                config.setdefault(section, {}).update(values)
    config.setdefault("llm", {})["base_url"] = os.getenv("OLLAMA_BASE_URL", config["llm"]["base_url"])
    config["llm"]["model"] = os.getenv("OLLAMA_MODEL", config["llm"]["model"])
    return config
