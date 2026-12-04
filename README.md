# FloodRelief AI — HackShpere 2026 starter project

A Python + Streamlit application for the HackShpere Flood Relief Camp and Supply Distribution challenge.

## What it does

- Reads the supplied TXT message pack as-is (no sample facts are embedded in the planning code).
- Uses one configurable language-model call to understand English/Roman Urdu messages and extract structured facts.
- Uses ordinary Python for calculations and rule validation.
- Builds six areas: shelter, food, transport, medical, budget, volunteer shifts.
- Accepts new messages after the first run and recalculates only affected planning sections (the model is called only to read the new message).
- Flags irrelevant/stale/conflicting messages and rejects infeasible proposals with a specific reason.
- Displays a numbered model trace and saves the plan + trace as JSON.
- Reads real token usage from the provider response. If the provider does not report usage, the app marks it unavailable rather than guessing.

## Important limitations / competition setup

1. The brief says the organizers may provide new constraints not present in the sample. This is a strong working foundation, not a guarantee that every unseen constraint is automatically understood. Test it with new messages and extend `relief/validator.py` for any new hard rules.
2. Use a model from the organizers' approved small-model list if you want the bonus. The organizers' list is not included in the student brief, so choose the exact model name they approve.
3. The application uses an OpenAI-compatible chat-completions endpoint. Configure its URL, API key and model in `.env`. Never commit `.env` or API keys.
4. The 2-minute full-run and 1-minute update limits depend on your provider, model and network. Test the actual model early.
5. The trace records the exact request text, response text, model identifier and provider-reported token counts. Do not edit or invent these values.

## Run on Windows

1. Install Python 3.10 or newer.
2. Extract this ZIP.
3. Open the folder in VS Code.
4. Open a terminal in the project folder and run:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env`.
6. Put your provider's API key and model name in `.env`.
7. Run:

   ```bash
   streamlit run app.py
   ```

The browser dashboard opens automatically. Alternatively double-click `run_windows.bat`.

## How to use

1. Upload the message `.txt` file or paste messages into the input box.
2. Click **Generate 5-day plan**.
3. Review all six sections, source facts, warnings and trace.
4. To simulate live updates, enter one new message and click **Process new message**.
5. Download `final_report.json` or `trace.json`.

## Project structure

- `app.py` — dashboard and user interaction.
- `relief/llm_reader.py` — language understanding and model trace.
- `relief/merge.py` — source-aware fact merging and affected-area detection.
- `relief/planner.py` — calculations and six plan sections.
- `relief/validator.py` — hard constraint checks and rejection reasons.
- `relief/storage.py` — report export.
- `sample_messages.txt` — practice pack based on the supplied student brief.

## Architecture to explain to judges

**TXT messages → AI reader → structured facts → Python planning/calculation → validation → dashboard + trace**

AI is used where language understanding is needed. Python is used for arithmetic and hard constraints. This keeps calculations explainable and reduces unnecessary model calls.

## Before the competition

- Confirm the approved model list and provider details with organizers.
- Test the API key, rate limits, response speed and actual token usage.
- Test conflicting counts, newer prices, closed roads, fund restrictions, cold-chain rules, doctor hours and invalid vehicle loads.
- Test at least one new constraint that is not in the sample.
- Push to Git regularly and submit the exact commit hash before code freeze.
