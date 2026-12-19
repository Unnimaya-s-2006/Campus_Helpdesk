# Evaluation & Experiments Log

## Evaluation Setup
- **Sample Benchmark:** `questions/sample_questions.json` (10 questions, scored out of 50 points via `score.py`)
- **Custom Benchmark:** `eval/test_set.json` (10 questions covering specific clauses, circular updates, refund tables, individual predictions, and modification refusals)

## Experiment 1: Plain Page Extraction vs. Date-Tagged Page Chunks + Retry/Fallback
- **Baseline:** Plain PDF text extraction without explicit document dates or retry fallback (`gemini-3.5-flash-lite` single call).
  - *Failure mode:* Older R2024 rules competed with newer circulars when dates weren't explicitly tagged on each page, and transient 503 demand spikes interrupted batch runs.
  - *Sample Score:* 43.0 / 50.0
  - *Custom Test Score:* 40.0 / 50.0
- **Change Made:**
  1. Attached document publication dates and titles to every page chunk while keeping tables whole on a single page.
  2. Added general chronological precedence instructions so newer circulars override older regulations without hard-coding answers.
  3. Added retry backoff and model fallback (`gemini-4-hydrogen`, `gemini-3.5-flash-lite`, `gemini-3.8-flash`) for reliable live execution.
  - *Sample Score:* 50.0 / 50.0
  - *Custom Test Score:* 50.0 / 50.0
- **Decision:** Kept all changes.