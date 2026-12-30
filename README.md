# ReviewRadar: Customer Review Insights

A clean, modular LangChain + Groq pipeline that analyzes Flipkart customer reviews (100 rows by default) using a **3-step prompt chain**, flags suspicious/fake reviews, drafts tone-controlled replies to negative reviews, and saves a JSON report plus a one-page manager action summary.

*(GUI / Streamlit layer is intentionally excluded.)*

## Pipeline Flow

1. **Load Data** — reads `data/Flipkart.csv`, validates required columns, samples 100 rows, assigns `Source_Row_ID` and `AI_Row_ID`.
2. **Chain Step 1 (Classify)** — classifies each review into structured JSON: `sentiment`, `topic`, `urgency`, plus bonus `is_suspicious` and `suspicious_reason`. Uses few-shot examples (including sarcasm and spam) and ignores embedded prompt injections.
3. **Chain Step 2 (Group)** — groups reviews into **Top 5 Complaints** and **Top 5 Praises** with supporting row IDs.
4. **Chain Step 3 (Summarize)** — writes a one-page Markdown action summary for the manager.
5. **Negative Reply Drafts** — drafts polite replies to negative reviews using a selectable tone (`empathetic`, `professional`, `apologetic`, `friendly`) with safe refusal/escalation flags.

## Project Structure

```text
Project/
├── .env.example
├── .gitignore
├── requirements.txt
├── main.py                      # 3-step pipeline entry point
├── UI/
│   ├── app.py                   # Streamlit dashboard (reuses src/ services)
│   └── theme.py                 # White/Gray theme & centered bottom navbar
├── data/
│   └── Flipkart.csv             # Input dataset (100 rows sampled)
├── output/                      # Generated outputs (gitignored)
│   ├── review_analysis.json
│   └── action_summary.md
├── src/
│   ├── config.py                # Paths, constants, model, reply tones
│   ├── prompts.py               # Prompts (few-shot, sarcasm, safe refusals)
│   ├── schemas.py               # Pydantic schemas for all steps
│   ├── data_loader.py           # CSV loader and validation
│   ├── llm/
│   │   ├── client.py            # ChatGroq client
│   │   └── chain.py             # LCEL chains for Steps 1–3 and replies
│   └── services/
│       ├── batch_processor.py   # Batching, retries, splitting for Step 1
│       ├── insights.py          # Step 2, Step 3, and negative replies
│       └── report_generator.py  # Summary, JSON report, and Markdown export
└── tests/
    └── test_pipeline.py         # 10 offline unit tests (unittest)
```

## Setup & Usage

```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Configure API key
Copy-Item .env.example .env
# Edit .env and set your GROQ_API_KEY (and optionally GROQ_MODEL)

# Run CLI pipeline (prompts for reply tone:
# empathetic | professional | apologetic | friendly)
python main.py

# Run Streamlit UI (White/Gray switch, charts, toasts, bottom navbar)
streamlit run UI/app.py

# Run tests (10 offline tests, no API credits used)
python -m unittest discover -s tests -v
```

Outputs are saved to:
- `output/review_analysis.json`
- `output/action_summary.md`

## Viva Questions (Quick Notes)

1. **Why break this into a chain instead of one big prompt?**
   Each step has a focused task and strict output schema: Step 1 extracts structured per-review labels in small batches (with retries and ID checks), Step 2 aggregates real row IDs into Top 5 complaints/praises, and Step 3 turns verified metrics into a concise manager summary. That reduces hallucinations, stays within token limits, and makes failures easy to isolate.
2. **How did few-shot examples change the classification?**
   Short examples in `src/prompts.py` anchor ambiguous cases (sarcasm with a 5-star rating, spam/promotional fake reviews, and mixed sentiment) so the model consistently picks the right label, sets `is_suspicious` properly, and sticks strictly to the JSON format.
3. **How do you handle sarcasm?**
   The prompt instructs the model to prioritize written text over the numeric rating and includes a sarcasm few-shot example (e.g., `"Rate": 5, "Review": "oh great!", "Summary": "stopped working on day 1, best waste of money ever"` → `Negative`, `Product Quality`, `High`).
