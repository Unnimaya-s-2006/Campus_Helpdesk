# Evaluation & Experiments Log

## Evaluation Setup
- **Sample Benchmark:** `questions/sample_questions.json` (10 questions, scored out of 50 points via `score.py`)
- **Custom Benchmark:** `eval/test_set.json` (10 questions covering specific clauses, circular updates, refund tables, individual predictions, and modification refusals)

## Experiment 1: Plain Page Extraction vs. Date-Tagged Page Chunks + Retry Backoff
- **Baseline:** Plain PDF text extraction without explicit document dates or retry backoff (`gemini-3.5-flash-lite` single call).
  - *Failure mode:* Older R2024 rules competed with newer circulars when dates weren't explicitly tagged on each page, and transient 503 demand spikes interrupted batch runs.
  - *Sample Score:* 43.0 / 50.0
  - *Custom Test Score:* 40.0 / 50.0
- **Change Made:**
  1. Attached document publication dates and titles to every page chunk while keeping tables whole on a single page.
  2. Added general chronological precedence instructions so newer circulars override older regulations without hard-coding answers.
  3. Added exponential-backoff retries (up to 3 attempts) on transient API/server errors and configurable model selection via `GEMINI_MODEL` (default: `gemini-3.5-flash-lite`).
  - *Sample Score:* 50.0 / 50.0
  - *Custom Test Score:* 50.0 / 50.0
- **Decision:** Kept all changes. Re-run `run_questions.py`, `score.py`, and `eval/evaluate.py` after any prompt edit to confirm live scores.