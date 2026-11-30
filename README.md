# Savor Safe

A local-first demonstration of document-based dietary constraint extraction and menu screening. **No paid service, API key, hosted LLM, or internet connection is required at runtime.** The baseline extractor and recommendation rules run in Python. Ollama can be run locally as an optional experiment; it is off by default and its use incurs no API charge.

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run ui.py --server.port 8501
```

The website opens at `http://localhost:8501` with an editable example dietary profile. Add or remove profile entries directly in the dashboard. Document parsers and the command-line document workflow remain in the codebase, but document upload is intentionally omitted from the demo UI for now. To run the command-line version, use `python app.py examples/dietary_restrictions.docx --radius-km 12`; it prints JSON. PDFs require PyMuPDF, DOCX uses the standard ZIP/XML format, and TXT uses Python's standard library. `config.yaml` centralizes local model, retrieval, and app defaults. No credentials belong in `.env`; `.env.example` documents the optional Ollama endpoint/model settings.

## Share the demo online for free

Streamlit Community Cloud can host the app at a public `streamlit.app` URL for free. It deploys from GitHub and supports public or private repositories. A public app can be deployed from a private repository, so the source code does not have to be public.

1. Create an empty GitHub repository, for example `savor-safe`. Do not add a README or license during repository creation.
2. From this project folder, connect and push the code (replace the URL with your repository URL):

   ```bash
   git add .
   git commit -m "Prepare Savor Safe demo"
   git branch -M main
   git remote add origin https://github.com/YOUR-USER/savor-safe.git
   git push -u origin main
   ```

3. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with GitHub, create an app, and select the repository, `main` branch, and `ui.py` entry point. Choose an app subdomain if you want a memorable URL, then deploy.
4. Open the new `https://….streamlit.app` link on a phone and make sure the demo loads.
5. Generate a QR image locally after you have the final URL. In your local Python environment, install the free QR package once with `python3 -m pip install "qrcode[pil]"`, then run:

   ```bash
   python3 -c 'import qrcode; qrcode.make("https://YOUR-APP.streamlit.app").save("savor-safe-qr.png")'
   ```

The QR image will be saved as `savor-safe-qr.png`; scanning it opens the hosted app. The free Community Cloud may put an app to sleep after 12 hours without traffic, and a visitor may need to wake it. Its resource limits and free plan can change. The app is a demo and should not be used to make real allergy-safety decisions.

## Architecture

- `document_loader.py` reads PDF, DOCX, and TXT and rejects empty/unsupported input.
- `chunker.py` splits longer documents; `vector_store.py` ranks chunks with a local keyword retriever. It makes no network calls and does not claim to generate vector embeddings.
- `constraint_extractor.py` uses conservative explicit phrase matching, retains evidence, and keeps allergy/intolerance/preference categories separate. An optional Ollama helper calls only `localhost` when explicitly enabled. The baseline is deterministic because a free hosted LLM is not assumed.
- `restaurant_finder.py` calculates Haversine distances from the configured Irvine point and filters by radius.
- `menu_evaluator.py` applies hard restrictions before preferences and returns unknowns instead of treating missing ingredient data as safe.
- `data/restaurants.json` is curated demonstration data with source links. `null` ingredient/allergen/nutrition values mean unknown; they are not negative claims. Restaurant distances are calculated from included coordinates and user-selected center.
- Fixed menu items are included in the recommendation output only when the listed ingredient and allergen data are complete and no profile conflict is found. Build-your-own options are grouped into `avoid`, `available`, and `verify`; an `available` option has been checked against the profile's restrictions using its documented component/allergen data, while unresolved options are kept under `verify`. Restaurant allergy notes remain visible because shared preparation may still create cross-contact risk.

## Limitations and safety

This is a demonstration, not medical advice or a guarantee of allergen safety. The local rule extractor is intentionally narrow; a user should review and correct the profile. Menu data is incomplete and can change. A missing ingredient or allergen list is unknown, and kitchen cross-contact is never assumed absent. People with allergies should confirm the full recipe and preparation practices directly with the restaurant.

Restaurant locations and menu landing pages are linked in the data file. Coordinates are location coordinates curated for the demonstration; distances are straight-line distances, not driving distances. `last_verified` identifies when the local source record was checked, not a restaurant guarantee.

## Free components

Python libraries listed in `requirements.txt` are open-source packages; their use has no per-request API cost. The UI uses local system fonts and makes no external API requests. The baseline retrieval uses local keyword ranking. Ollama models run on the user's machine and are not downloaded or called automatically.
