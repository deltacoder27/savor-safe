import json
import re
import urllib.request
from .schemas import Constraint, DietaryProfile


TERMS = {
    "allergens": {"peanuts": [r"\bpeanut(s)?\b"], "tree nuts": [r"\btree nuts?\b", r"\balmond(s)?\b", r"\bwalnut(s)?\b", r"\bcashew(s)?\b"], "dairy": [r"\bdairy\b", r"\bmilk allergy\b"], "shellfish": [r"\bshellfish\b", r"\bshrimp allergy\b"], "gluten": [r"\bgluten allergy\b", r"\bceliac\b"]},
    "intolerances": {"lactose": [r"\blactose intoleran\w*\b"], "gluten": [r"\bgluten intoleran\w*\b"]},
    "food_restrictions": {"chicken": [r"\bchicken\b"], "pork": [r"\bpork\b"]},
    "preferences": {"vegetarian": [r"\bvegetarian\b"], "vegan": [r"\bvegan\b"], "high protein": [r"\bhigh[- ]protein\b"]},
}


def _evidence(text: str, patterns: list[str]) -> str | None:
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", text):
        if any(re.search(p, sentence, re.I) for p in patterns):
            return sentence.strip()
    return None


def extract_constraints(text: str, ollama: dict | None = None) -> DietaryProfile:
    profile = DietaryProfile()
    # Optional local Ollama RAG context is used only for long files when explicitly enabled.
    if ollama and ollama.get("enabled") and len(text) > 1800:
        from .chunker import chunk_text
        from .vector_store import LocalRetriever
        chunks = chunk_text(text, int(ollama.get("chunk_size", 900)), int(ollama.get("chunk_overlap", 150)))
        context = "\n".join(LocalRetriever(chunks).retrieve("allergies intolerances dietary restrictions foods avoid nutrition preferences", ollama.get("top_k", 6)))
        text = context
    for category, dictionary in TERMS.items():
        destination = getattr(profile, category)
        for name, patterns in dictionary.items():
            evidence = _evidence(text, patterns)
            if not evidence:
                continue
            allergy = category == "allergens" and bool(re.search(r"allerg\w*|anaphyl\w*", evidence, re.I))
            if category == "allergens" and not allergy:
                continue
            if category == "food_restrictions" and not re.search(r"\b(can(?:not|'t)|cannot|must not|avoid|exclude|does not eat|don't eat|do not eat|unable to eat)\b", evidence, re.I):
                continue
            if category == "preferences" and re.search(r"\b(not|isn't|is not)\s+" + re.escape(name) + r"\b", evidence, re.I):
                continue
            # Avoid converting positive tolerance statements into constraints.
            if re.search(rf"\b(no|not|without)\s+(known\s+)?{re.escape(name)}\s+(allerg|intoleran)", evidence, re.I):
                continue
            destination.append(Constraint(name=name, restriction_type="allergy" if allergy else category.removesuffix("s"), evidence=evidence))
    return profile


def extract_with_ollama(text: str, base_url="http://localhost:11434", model="llama3.1") -> dict:
    """Optional local model call. Never required and never sends text off-device."""
    prompt = "Extract only explicit dietary constraints from the document. Return JSON with allergens, intolerances, food_restrictions, preferences, nutritional_goals. Preserve short verbatim evidence. Do not infer. Document:\n" + text
    body = json.dumps({"model": model, "prompt": prompt, "stream": False, "format": "json"}).encode()
    req = urllib.request.Request(base_url.rstrip("/") + "/api/generate", body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=90) as response:
        return json.loads(json.loads(response.read()).get("response", "{}"))
