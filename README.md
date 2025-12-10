# Mini Agentic Pipeline — Assignment

## Overview
This repository implements a Mini Agentic Pipeline demonstrating:
- Retriever: FAISS vector store over 8 documents (KB).
- Reasoner: LLM-driven decision making using versioned prompts.
- Actor: Local CSV acting as a tool (prices.csv).
- Controller: Orchestrates flow, logs full trace, and outputs final answers.

## Setup
1. Clone repo.
2. Create a Python venv and install dependencies:

python -m venv venv
source venv/bin/activate # or venv\Scripts\activate on Windows
pip install -r requirements.txt

3. Copy `.env.example` to `.env` and set `OPENAI_API_KEY`.
4. (Optional) adjust prompts in `prompts/`.

## Run
1. Build index and run tests:

python tests/run_tests.py

This runs the 10 test queries and writes `tests/test_results.json` and `trace_log.jsonl`.

2. Evaluate latencies:

## Design decisions
- Chose CSV actor for reproducibility and to ensure offline demo capability.
- Embeddings model: `text-embedding-3-small` (OpenAI). Swap if needed.
- Prompt versioning: `prompts/reasoner_v1.txt` used to decide; `v2` used to produce final answer.
- Logs are written in `trace_log.jsonl` for per-step analysis.

## Known limitations
- Very simple decision parser for "CALL_TOOL". In production, use structured response or code-interpretable JSON from LLM.
- Price freshness is limited to `data/prices.csv`.
- FAISS index built at runtime; index persistence could be added.

## Demo video plan (link here)
See `demo_instructions.md` for a step-by-step demo script to record 5–8 minute video covering architecture, code walkthrough, and 3–4 live queries.
