import re
from .schemas import DietaryProfile, Evaluation


ALIASES = {"peanuts": ["peanut", "groundnut"], "tree nuts": ["almond", "walnut", "cashew", "pecan", "pistachio", "hazelnut"], "dairy": ["milk", "cream", "cheese", "butter", "yogurt", "dairy"], "shellfish": ["shrimp", "prawn", "crab", "lobster", "shellfish"], "gluten": ["wheat", "barley", "rye", "gluten"], "chicken": ["chicken", "pollo"], "pork": ["pork", "bacon", "ham", "prosciutto", "carnitas"]}


def _contains(text: str, ingredient: str) -> bool:
    terms = ALIASES.get(ingredient.lower(), [ingredient.lower()])
    return any(re.search(r"\b" + re.escape(term) + r"\b", text, re.I) for term in terms)


def evaluate_menu_item(item: dict, profile: DietaryProfile) -> Evaluation:
    name = item.get("name", "Unnamed item")
    known = item.get("ingredients")
    description = item.get("description") or ""
    text = " ".join(known or []) + " " + description + " " + name
    conflicts, concerns = [], []
    hard = profile.allergens + profile.intolerances + profile.food_restrictions
    for constraint in hard:
        if _contains(text, constraint.name):
            conflicts.append(f"{constraint.name} appears in the listed item information ({constraint.evidence or constraint.restriction_type}).")
    screened_allergens = {value.lower() for value in item.get("screened_allergens", [])}
    profile_allergens = {constraint.name.lower() for constraint in profile.allergens}
    allergen_coverage = item.get("allergens_complete", False) or profile_allergens.issubset(screened_allergens)
    if item.get("allergens") is None or not allergen_coverage:
        concerns.append("A complete allergen list is not documented; verify directly with the restaurant.")
    elif any(_contains(" ".join(item["allergens"]), c.name) for c in profile.allergens):
        conflicts.extend(f"Listed allergen: {c.name}." for c in profile.allergens if _contains(" ".join(item["allergens"]), c.name))
    unknown = []
    screened = {value.lower() for value in item.get("screened_restrictions", [])}
    profile_restrictions = {constraint.name.lower() for constraint in profile.intolerances + profile.food_restrictions}
    restriction_coverage = item.get("ingredients_complete", False) or profile_restrictions.issubset(screened)
    if known is None or not restriction_coverage:
        unknown.append("Complete ingredient list is unavailable.")
    if profile.allergens:
        unknown.append("Preparation and cross-contact practices are unknown; contact the restaurant about allergies.")
    matches = []
    labels = [s.lower() for s in item.get("dietary_labels", [])]
    nutrition = item.get("nutrition") or {}
    for pref in profile.preferences + profile.nutritional_goals:
        goal = pref.name.lower().strip()
        if goal in labels:
            matches.append(pref.name)
        elif goal == "high protein" and (nutrition.get("protein_g") or 0) >= 20:
            matches.append(pref.name)
        else:
            calorie_target = re.search(r"(?:under|below|at most|maximum|max|<=)\s*(\d+)\s*(?:cal|calories)?", goal)
            protein_target = re.search(r"(?:at least|over|more than|>=)\s*(\d+)\s*g?\s*protein", goal)
            sodium_target = re.search(r"(?:under|below|at most|maximum|max|<=)\s*(\d+)\s*mg\s*sodium", goal)
            if calorie_target and nutrition.get("calories") is not None and nutrition["calories"] <= int(calorie_target.group(1)):
                matches.append(pref.name)
            elif protein_target and nutrition.get("protein_g") is not None and nutrition["protein_g"] >= int(protein_target.group(1)):
                matches.append(pref.name)
            elif sodium_target and nutrition.get("sodium_mg") is not None and nutrition["sodium_mg"] <= int(sodium_target.group(1)):
                matches.append(pref.name)
    score = max(0, 100 - 100 * len(conflicts)) + 10 * len(matches)
    unresolved = [detail for detail in unknown if "cross-contact" not in detail.lower()]
    status = "excluded" if conflicts else "insufficient_information" if unresolved or concerns else "potential_match"
    if conflicts:
        explanation = "Excluded because " + "; ".join(conflicts)
    elif unresolved or concerns:
        explanation = "No documented conflict was identified in the available menu data, but key details are unknown. This is not confirmation of safety."
    elif unknown:
        explanation = "No listed ingredient or allergen conflicts with the profile. Cross-contact and preparation practices remain unknown; verify directly with the restaurant."
    else:
        explanation = "No listed conflict was identified from the available information."
    return Evaluation(name, status, conflicts, concerns, unknown, matches, score, explanation)
