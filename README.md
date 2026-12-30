# AI Customer Review Analysis

A modular Python pipeline that samples Flipkart customer reviews, classifies each review using a Groq-hosted LLM with structured Pydantic outputs (`sentiment`, `topic`, `urgency`), and generates an aggregated JSON business analysis report.

## Project Structure

```text
Project/
├── .env.example                 # Environment variable template
├── .gitignore                   # Git ignore rules
├── requirements.txt             # Direct project dependencies
├── main.py                      # Application entry point
├── data/
│   └── Flipkart.csv             # Input customer reviews dataset
├── output/                      # Generated JSON reports (gitignored)
│   └── review_analysis.json
├── src/
│   ├── __init__.py
│   ├── config.py                # Paths, pipeline parameters, and LLM defaults
│   ├── prompts.py               # Classification prompt template
│   ├── schemas.py               # Pydantic schemas for structured outputs
│   ├── data_loader.py           # CSV loading, validation, sampling, ID mapping
│   ├── llm/
│   │   ├── __init__.py
│   │   ├── client.py            # ChatGroq client factory
│   │   └── chain.py             # LCEL prompt | LLM | parser chain builder
│   └── services/
│       ├── __init__.py
│       ├── batch_processor.py   # Batching, retries, ID checks, recursive split
│       └── report_generator.py  # Aggregation, business findings, JSON export
└── tests/
    └── test_pipeline.py         # Offline unit and parity tests (unittest)
```

## Setup

1. Create and activate a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Configure environment variables:

   ```powershell
   Copy-Item .env.example .env
   ```

   Edit `.env` and set your `GROQ_API_KEY` (and optionally `GROQ_MODEL`).

## Usage

Run the full classification and reporting pipeline:

```powershell
python main.py
```

The final report is written to `output/review_analysis.json`.

## Validation

Run the offline test suite (no API credits required):

```powershell
python -m unittest discover -s tests -v
```
