import json
import tempfile
import unittest
from pathlib import Path

from healthy_options.document_loader import load_document
from healthy_options.constraint_extractor import extract_constraints
from healthy_options.menu_evaluator import evaluate_menu_item
from healthy_options.restaurant_finder import find_restaurants, haversine_km
from healthy_options.schemas import Constraint, DietaryProfile
from healthy_options.recommendation_engine import recommend, evaluate_build_your_own
from healthy_options.pipeline import run_demo

ROOT = Path(__file__).resolve().parents[1]


class CoreWorkflowTests(unittest.TestCase):
    def test_sample_docx_extraction_preserves_evidence(self):
        text, metadata = load_document(ROOT / "examples/dietary_restrictions.docx")
        profile = extract_constraints(text)
        self.assertEqual(metadata["format"], "docx")
        self.assertEqual([(x.name, x.restriction_type) for x in profile.allergens], [("peanuts", "allergy")])
        self.assertEqual({x.name for x in profile.food_restrictions}, {"chicken", "pork"})
        self.assertIn("peanut allergy", profile.allergens[0].evidence)
        self.assertFalse(profile.intolerances)

    def test_txt_and_empty_or_unsupported_documents(self):
        with tempfile.TemporaryDirectory() as temp:
            txt = Path(temp) / "profile.txt"
            txt.write_text("Avoid dairy.")
            self.assertEqual(load_document(txt)[0], "Avoid dairy.")
            txt.write_text("  ")
            with self.assertRaises(ValueError):
                load_document(txt)
            bad = Path(temp) / "profile.csv"
            bad.write_text("text")
            with self.assertRaises(ValueError):
                load_document(bad)

    def test_pdf_support_when_optional_dependency_installed(self):
        try:
            import fitz
        except ImportError:
            self.skipTest("PyMuPDF is a free optional dependency; install requirements.txt for PDF support")
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "profile.pdf"
            doc = fitz.open()
            page = doc.new_page()
            page.insert_text((72, 72), "Peanut allergy.")
            doc.save(path)
            doc.close()
            self.assertIn("Peanut allergy", load_document(path)[0])

    def test_does_not_infer_restriction_from_positive_mention(self):
        profile = extract_constraints("I can eat chicken. Chicken is fine for me.")
        self.assertEqual(profile.food_restrictions, [])

    def test_known_conflict_beats_preferences(self):
        profile = DietaryProfile(allergens=[Constraint("peanuts", "allergy", evidence="Peanut allergy.")], preferences=[Constraint("high protein", "preference")])
        result = evaluate_menu_item({"name": "Peanut protein bowl", "ingredients": ["peanuts"], "allergens": None}, profile)
        self.assertEqual(result.status, "excluded")
        self.assertEqual(result.score, 0)

    def test_missing_allergen_data_is_unknown_not_safe(self):
        profile = DietaryProfile(allergens=[Constraint("peanuts", "allergy")])
        result = evaluate_menu_item({"name": "Veggie bowl", "ingredients": None, "allergens": None}, profile)
        self.assertEqual(result.status, "insufficient_information")
        self.assertTrue(any("cross-contact" in item for item in result.unknown_information))

    def test_haversine_and_radius_search(self):
        self.assertAlmostEqual(haversine_km(0, 0, 0, 1), 111.2, delta=0.2)
        places = find_restaurants(radius_km=3)
        self.assertTrue(places)
        self.assertTrue(all(p["distance_km"] <= 3 for p in places))
        self.assertEqual(places, sorted(places, key=lambda x: x["distance_km"]))

    def test_dataset_has_explicit_unknown_fields(self):
        places = json.loads((ROOT / "data/restaurants.json").read_text())
        self.assertGreaterEqual(len(places), 5)
        for place in places:
            self.assertIsInstance(place["latitude"], (int, float))
            for item in place["menu_items"]:
                for key in ("ingredients", "allergens", "nutrition"):
                    self.assertIn(key, item)

    def test_only_fully_documented_nonconflicting_fixed_items_are_shown(self):
        profile = DietaryProfile(allergens=[Constraint("peanuts", "allergy")], food_restrictions=[Constraint("chicken", "food_restriction"), Constraint("pork", "food_restriction")])
        items = [
            {"name": "Lentil soup", "ingredients": ["lentils"], "ingredients_complete": True, "allergens": ["wheat"], "allergens_complete": True},
            {"name": "Chicken soup", "ingredients": ["chicken"], "ingredients_complete": True, "allergens": [], "allergens_complete": True},
            {"name": "Unknown bowl", "ingredients": None, "ingredients_complete": False, "allergens": None, "allergens_complete": False},
        ]
        shown = recommend(items, profile)
        self.assertEqual([item["name"] for item, _ in shown], ["Lentil soup"])

    def test_build_your_own_flags_chicken_and_pork_choices_to_avoid(self):
        profile = DietaryProfile(food_restrictions=[Constraint("chicken", "food_restriction"), Constraint("pork", "food_restriction")])
        groups = [{"group": "Protein", "options": [
            {"name": "Chicken", "ingredients": ["chicken"], "ingredients_complete": True, "allergens": [], "allergens_complete": True},
            {"name": "Carnitas", "ingredients": ["pork"], "ingredients_complete": True, "allergens": [], "allergens_complete": True},
            {"name": "Steak", "ingredients": ["beef"], "ingredients_complete": False, "allergens": None, "allergens_complete": False},
        ]}]
        result = evaluate_build_your_own(groups, profile)[0]
        self.assertEqual({item["option"] for item in result["avoid"]}, {"Chicken", "Carnitas"})
        self.assertEqual(result["verify"], ["Steak"])

    def test_sample_profile_cross_references_real_demo_menus(self):
        result = run_demo(ROOT / "examples/dietary_restrictions.docx", radius_km=15)
        restaurants = result["restaurants"]
        self.assertTrue(any(place["recommendations"] for place in restaurants))
        for place in restaurants:
            for item, evaluation in place["recommendations"]:
                self.assertEqual(evaluation.status, "potential_match")
                self.assertTrue(item["ingredients_complete"])
                self.assertTrue(item["allergens_complete"])
            if place["build_your_own_options"]:
                groups = place["build_your_own_options"]
                avoid = {entry["option"] for group in groups for entry in group["avoid"]}
                self.assertTrue({"Chicken", "Carnitas"}.issubset(avoid) or "Grilled Chicken" in avoid)


if __name__ == "__main__":
    unittest.main()
