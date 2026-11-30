from .menu_evaluator import evaluate_menu_item


def recommend(items: list[dict], profile):
    evaluated = [(item, evaluate_menu_item(item, profile)) for item in items]
    # Fixed dishes with a known conflict or incomplete ingredient/allergen data are
    # omitted from the selectable recommendation list.
    eligible = [pair for pair in evaluated if pair[1].status == "potential_match"]
    return sorted(eligible, key=lambda pair: (-pair[1].score, pair[1].dish_name))


def evaluate_build_your_own(groups: list[dict], profile):
    """Return custom-order components grouped as avoid, available, or verify."""
    result = []
    for group in groups:
        buckets = {"avoid": [], "available": [], "verify": []}
        for option in group.get("options", []):
            evaluation = evaluate_menu_item(option, profile)
            if evaluation.status == "excluded":
                buckets["avoid"].append({"option": option["name"], "reasons": evaluation.identified_conflicts})
            elif evaluation.status == "potential_match":
                buckets["available"].append({"option": option["name"], "ingredients": option.get("ingredients", []), "ingredient_data_complete": option.get("ingredients_complete", False), "allergens": option.get("allergens"), "note": evaluation.explanation})
            else:
                buckets["verify"].append(option["name"])
        result.append({"group": group["group"], **buckets})
    return result
