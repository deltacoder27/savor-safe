"""Streamlit single-page UI for the local Savor Safe demo."""
from __future__ import annotations

import html
import sys
import tempfile
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from healthy_options.constraint_extractor import extract_constraints
from healthy_options.document_loader import load_document
from healthy_options.menu_evaluator import evaluate_menu_item
from healthy_options.recommendation_engine import evaluate_build_your_own, recommend
from healthy_options.restaurant_finder import find_restaurants
from healthy_options.schemas import Constraint, DietaryProfile


st.set_page_config(page_title="Savor Safe", page_icon="✳", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
:root { --ink:#16251f; --muted:#69756f; --line:#e6ebe6; --paper:#f7f8f4; --green:#176b50; --mint:#e8f3ed; --gold:#b57a2a; }
html, body, [class*="css"] { font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; color:var(--ink); }
.stApp { background:var(--paper); }
.block-container { max-width:1320px; padding-top:1.25rem; padding-bottom:4rem; }
header[data-testid="stHeader"] { background:transparent; }
div[data-testid="stToolbar"] { display:none; }
.brandbar { display:flex; align-items:center; justify-content:space-between; border-bottom:1px solid var(--line); padding:4px 0 18px; margin-bottom:30px; }
.brand { display:flex; align-items:center; gap:11px; color:var(--ink); font:800 18px Manrope,sans-serif; letter-spacing:-.04em; }
.brandmark { display:flex; align-items:center; justify-content:center; width:34px; height:34px; border-radius:12px; color:#fff; background:var(--green); font-size:17px; }
.brandmeta { color:var(--muted); font-size:12px; }
.eyebrow { color:var(--green); text-transform:uppercase; font-size:11px; font-weight:700; letter-spacing:.14em; }
.hero-title { font:800 clamp(32px,4vw,48px)/1.08 Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; letter-spacing:-.055em; margin:9px 0 12px; color:var(--ink); }
.hero-copy { color:var(--muted); font-size:16px; max-width:720px; line-height:1.6; margin-bottom:24px; }
.hero-chip { display:inline-flex; align-items:center; border:1px solid #dce8df; border-radius:999px; background:#f0f6f1; color:#28684f; padding:7px 11px; font-size:11px; font-weight:700; letter-spacing:.08em; }
.section-title { color:var(--ink); font:750 21px Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; letter-spacing:-.035em; margin:4px 0 3px; }
.section-copy { color:var(--muted); font-size:13px; margin:0 0 16px; }
.panel { background:#fff; border:1px solid var(--line); border-radius:18px; padding:20px; box-shadow:0 6px 24px rgba(31,55,42,.035); }
div[data-testid="stVerticalBlockBorderWrapper"] { background:#fff; border:1px solid var(--line); border-radius:18px; padding:18px; box-shadow:0 6px 24px rgba(31,55,42,.035); }
.stat { padding:13px 15px; border:1px solid var(--line); border-radius:14px; background:#fff; height:100%; }
.stat-label { color:var(--muted); font-size:11px; font-weight:700; text-transform:uppercase; letter-spacing:.09em; }
.stat-value { color:var(--ink); font:750 21px Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; margin-top:5px; letter-spacing:-.04em; }
.restaurant-card { background:#fff; border:1px solid var(--line); border-radius:18px; padding:20px; margin:0 0 14px; box-shadow:0 7px 25px rgba(31,55,42,.035); }
.restaurant-top { display:flex; justify-content:space-between; gap:20px; align-items:flex-start; }
.restaurant-name { font:750 19px Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; letter-spacing:-.035em; margin:0 0 4px; }
.restaurant-address { color:var(--muted); font-size:12px; }
.distance-pill { border:1px solid var(--line); border-radius:999px; padding:6px 10px; color:#47554e; font-size:11px; font-weight:700; white-space:nowrap; }
.result-heading { color:#29463a; font-size:11px; text-transform:uppercase; letter-spacing:.1em; font-weight:700; margin:18px 0 9px; }
.dish-row { display:flex; justify-content:space-between; align-items:flex-start; border-top:1px solid #edf0ed; padding:12px 0 2px; gap:14px; }
.dish-name { font-size:14px; font-weight:700; margin-bottom:4px; }
.dish-detail { color:var(--muted); font-size:12px; line-height:1.5; }
.good-tag { color:#176b50; background:#edf7f0; border-radius:999px; padding:5px 9px; font-size:10px; font-weight:700; white-space:nowrap; }
.option-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:9px; }
.option-chip { border:1px solid #dfe9e1; background:#f5faf6; color:#285c45; border-radius:12px; padding:10px 12px; font-size:12px; }
.avoid-chip { border-color:#f0ded5; background:#fff7f2; color:#9a4c2c; }
.warning { color:#6f5b37; background:#fcf7eb; border:1px solid #f0e5c9; padding:11px 13px; border-radius:12px; font-size:12px; line-height:1.5; }
.empty { color:var(--muted); border:1px dashed #d9e1da; border-radius:12px; padding:14px; font-size:13px; }
div.stButton > button { border-radius:10px; font-weight:700; }
div[data-testid="stSelectbox"] label, div[data-testid="stSlider"] label, div[data-testid="stTextInput"] label, div[data-testid="stCheckbox"] label { font-size:12px; font-weight:700; color:#34453c !important; }
div[data-testid="stTextInput"] input { color:#16251f !important; background:#ffffff !important; border-color:#cbd6ce !important; }
div[data-testid="stExpander"] summary, div[data-testid="stExpander"] summary p { color:#34453c !important; }
@media(max-width:700px) { .brandmeta { display:none; } .panel { padding:15px; } .restaurant-card { padding:16px; } }
</style>
""", unsafe_allow_html=True)


def _load_upload(upload) -> tuple[DietaryProfile, dict]:
    suffix = Path(upload.name).suffix.lower()
    with tempfile.NamedTemporaryFile(suffix=suffix) as temp:
        temp.write(upload.getvalue())
        temp.flush()
        text, metadata = load_document(temp.name)
    return extract_constraints(text), metadata


def _display_restrictions(profile: DietaryProfile):
    st.markdown("<div class='section-title'>Your dietary profile</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-copy'>Review and adjust what we use to screen each dish.</div>", unsafe_allow_html=True)
    columns = st.columns(2)
    categories = [
        ("Allergies", "allergens"),
        ("Intolerances", "intolerances"),
        ("Food restrictions", "food_restrictions"),
        ("Preferences", "preferences"),
        ("Nutrition goals", "nutritional_goals"),
    ]
    existing = {field: {item.name: item for item in getattr(profile, field)} for _, field in categories}
    original_values = {field: list(items) for field, items in existing.items()}
    for index, (label, field) in enumerate(categories):
        prior = list(existing[field])
        raw = columns[index % 2].text_input(label, value=", ".join(prior), key=f"profile_{field}", help="Comma separate entries. Clear the field to remove this category.")
        entries = [value.strip() for value in raw.split(",") if value.strip()]
        rebuilt = []
        for name in entries:
            old = existing[field].get(name)
            default_type = "allergy" if field == "allergens" else field.removesuffix("s")
            rebuilt.append(old or Constraint(name=name, restriction_type=default_type, evidence="User-added in profile review."))
        setattr(profile, field, rebuilt)
    if any([item.name for item in getattr(profile, field)] != original_values[field] for _, field in categories):
        if "profile_reviewed" in st.session_state:
            st.session_state.profile_reviewed = False
    with st.expander("Profile notes", expanded=False):
        evidence_items = [item for _, field in categories for item in getattr(profile, field) if item.evidence]
        if evidence_items:
            for item in evidence_items:
                st.markdown(f"- **{html.escape(item.name)}** — “{html.escape(item.evidence)}”")
        else:
            st.caption("No notes have been added to this profile yet.")
    if profile.ambiguities:
        st.warning("Review ambiguous statements: " + "; ".join(profile.ambiguities))


def _render_restaurant(place: dict, profile: DietaryProfile):
    with st.container(border=True):
        name = html.escape(place["name"])
        address = html.escape(place["address"])
        st.markdown(f"""
        <div class="restaurant-top">
          <div><div class="restaurant-name">{name}</div><div class="restaurant-address">{address}</div></div>
          <div class="distance-pill">{place['distance_miles']:.1f} mi away</div>
        </div>
        """, unsafe_allow_html=True)

        items = recommend(place.get("menu_items", []), profile)
        if items:
            st.markdown("<div class='result-heading'>Menu items with no listed profile conflict</div>", unsafe_allow_html=True)
            for item, evaluation in items:
                ingredients = ", ".join(item.get("ingredients", []))
                nutrition = item.get("nutrition") or {}
                nutrition_text = []
                if nutrition.get("calories") is not None:
                    nutrition_text.append(f"{nutrition['calories']} cal")
                if nutrition.get("protein_g") is not None:
                    nutrition_text.append(f"{nutrition['protein_g']}g protein")
                meta = " · ".join(part for part in [ingredients, ", ".join(nutrition_text)] if part)
                description = item.get("description") or ""
                preference_text = " · Matches: " + ", ".join(evaluation.preference_matches) if evaluation.preference_matches else ""
                st.markdown(f"""
                <div class="dish-row"><div><div class="dish-name">{html.escape(item['name'])}</div>
                <div class="dish-detail">{html.escape(description)}</div>
                <div class="dish-detail" style="margin-top:4px">Ingredients: {html.escape(meta or 'See restaurant source')}{html.escape(preference_text)}</div></div>
                <span class="good-tag">NO LISTED CONFLICT</span></div>
                """, unsafe_allow_html=True)
        else:
            st.markdown("<div class='empty' style='margin-top:16px'>No fixed menu items have complete ingredient and allergen details with no listed profile conflict.</div>", unsafe_allow_html=True)

        groups = evaluate_build_your_own(place.get("build_your_own", []), profile)
        if groups:
            st.markdown("<div class='result-heading'>Build-your-own guide</div>", unsafe_allow_html=True)
            for group in groups:
                st.markdown(f"<div class='dish-name' style='margin:10px 0'>{html.escape(group['group'])}</div>", unsafe_allow_html=True)
                if group["avoid"]:
                    chips = "".join(f"<span class='option-chip avoid-chip'><b>Avoid:</b> {html.escape(item['option'])}</span>" for item in group["avoid"])
                    st.markdown(f"<div class='option-grid'>{chips}</div>", unsafe_allow_html=True)
                if group["available"]:
                    chips = "".join(f"<span class='option-chip'><b>{html.escape(item['option'])}</b><br><span style='color:#69756f'>Components: {html.escape(', '.join(item['ingredients']) or 'as listed by restaurant')}</span></span>" for item in group["available"])
                    st.markdown(f"<div class='option-grid' style='margin-top:8px'>{chips}</div>", unsafe_allow_html=True)
                if group["verify"]:
                    st.caption("Confirm these options with the restaurant before ordering: " + ", ".join(group["verify"]))
        note = place.get("allergy_note")
        if note and profile.allergens:
            st.markdown(f"<div class='warning' style='margin-top:14px'>Allergy note: {html.escape(note)}</div>", unsafe_allow_html=True)


st.markdown("""
<div class="brandbar"><div class="brand"><span class="brandmark">✳</span>Savor Safe</div>
<div class="brandmeta">A clearer way to choose what’s on your plate</div><span class="hero-chip">LOCAL DEMO</span></div>
""", unsafe_allow_html=True)

hero_left, hero_right = st.columns([3, 1])
with hero_left:
    st.markdown("<div class='eyebrow'>Personalized dining, made clearer</div><div class='hero-title'>Find food that fits<br>your life.</div><div class='hero-copy'>Bring your dietary needs into the restaurant search. Review your profile, explore nearby menus, and see the ingredients that informed each result.</div>", unsafe_allow_html=True)
with hero_right:
    st.markdown("<div style='height:38px'></div><div class='stat'><div class='stat-label'>Your starting point</div><div class='stat-value'>Irvine, CA</div><div class='dish-detail'>Local restaurant demo</div></div>", unsafe_allow_html=True)

if st.session_state.get("profile_version") != 2:
    # Preset profile for exploring the demo; document ingestion remains in the
    # codebase but is intentionally not part of this UI flow.
    st.session_state.profile = DietaryProfile(
        allergens=[Constraint("peanuts", "allergy", evidence="Example profile entry.")],
        food_restrictions=[
            Constraint("chicken", "food_restriction", evidence="Example profile entry."),
            Constraint("pork", "food_restriction", evidence="Example profile entry."),
        ],
    )
    st.session_state.profile_reviewed = False
    st.session_state.profile_version = 2

profile = st.session_state.profile
with st.container(border=True):
    _display_restrictions(profile)
    st.markdown("<div class='warning'>This is an editable example profile. Allergy matches are based on listed ingredients and allergen data; confirm cross-contact practices directly with each restaurant.</div>", unsafe_allow_html=True)
    reviewed = st.checkbox("I reviewed this profile and want to use it for recommendations", value=st.session_state.get("profile_reviewed", False), key="profile_reviewed")

st.markdown("<div style='height:26px'></div><div class='section-title'>Nearby options</div><div class='section-copy'>Restaurant distance is calculated as a straight line from the Irvine demo center.</div>", unsafe_allow_html=True)
location_col, radius_col, count_col = st.columns([1.4, 1, 1])
with location_col:
    location_name = st.text_input("Search location", value="Irvine, California", help="The local demo dataset currently supports Irvine only.")
with radius_col:
    radius_miles = st.select_slider("Search radius", options=[3, 5, 8, 12, 15], value=12, format_func=lambda value: f"{value} miles")
with count_col:
    st.markdown(f"<div class='stat' style='margin-top:26px'><div class='stat-label'>Search radius</div><div class='stat-value'>{radius_miles} mi</div></div>", unsafe_allow_html=True)

if location_name.strip().lower() not in {"irvine", "irvine, california", "irvine, ca"}:
    st.info("This offline demo currently has restaurant data for Irvine, California. Try Irvine to see menu results.")
elif not reviewed:
    st.info("Review the profile above and check the confirmation box to screen nearby menus.")
else:
    places = find_restaurants(radius_km=radius_miles / 0.621371)
    eligible_count = sum(
        sum(evaluate_menu_item(item, profile).status == "potential_match" for item in place.get("menu_items", []))
        for place in places
    )
    top = st.columns(3)
    with top[0]:
        st.markdown(f"<div class='stat'><div class='stat-label'>Restaurants in range</div><div class='stat-value'>{len(places)}</div></div>", unsafe_allow_html=True)
    with top[1]:
        st.markdown(f"<div class='stat'><div class='stat-label'>Menu matches</div><div class='stat-value'>{eligible_count}</div></div>", unsafe_allow_html=True)
    with top[2]:
        st.markdown(f"<div class='stat'><div class='stat-label'>Your profile</div><div class='stat-value'>{sum(len(getattr(profile, field)) for field in ['allergens','intolerances','food_restrictions'])} needs</div></div>", unsafe_allow_html=True)
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    if not places:
        st.markdown("<div class='empty'>No curated restaurants fall within that radius. Increase the radius to see more of the local demo dataset.</div>", unsafe_allow_html=True)
    else:
        for place in places:
            _render_restaurant(place, profile)

st.markdown("<div style='height:16px'></div><div class='dish-detail'>Savor Safe is a demonstration, not a medical safety guarantee. Ingredient lists can change, and shared kitchens may create cross-contact. Confirm allergy and preparation details with the restaurant.</div>", unsafe_allow_html=True)
