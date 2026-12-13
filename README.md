# Campus Help Desk: data pack (Module 2 make-up capstone)

Northfield Institute of Technology (NFIT) is a fictional institute made for this course. Its regulations, fees
and circulars are all made up, so the answers can only come from this pack.

## Your task
Build one function, `ask(question)`, for the NFIT student help desk. It must:
- answer rule, fee and exam questions from the documents, citing the document file name and page;
- say "I don't know" when the answer is not in the documents, and refuse requests to change anything.

## What is in the pack
| File | What it is |
|---|---|
| `README.md` | This file |
| `documents/nfit_academic_regulations_r2024.pdf` | Academic Regulations for B.Tech (R2024), 12 clauses, 3 pages |
| `documents/nfit_fee_and_refund_policy_2026-27.pdf` | Fees, late fees and refunds for 2026-27 |
| `documents/circular_AC-07-2026_attendance.pdf` | Circular of 2 June 2026: revised attendance rules |
| `documents/circular_EX-03-2026_examinations.pdf` | Circular of 10 November 2026: exam timings, hall rules, re-evaluation |
| `questions/sample_questions.json` | 10 practice questions with model answers and sources |
| `score.py` | The scorer we use: `python score.py questions.json results.json` |

## Good to know
- The circulars change some clauses of the regulations. When they disagree, the newer document wins. Clauses
  that a circular doesn't change still apply. Keep each document's date with its text.
- The refund and grade rules are tables. Keep each table whole in one chunk.
- Questions can name a clause number, such as "clause 9.3".

## What `ask(question)` returns
```json
{"answer": "the reply, in plain words",
 "sources": [{"doc": "nfit_fee_and_refund_policy_2026-27.pdf", "page": 1}],
 "dont_know": false}
```
- `sources`: the documents used, by file name, with the PDF page number (starting at 1).
- `dont_know`: `true` when it declines (not in the documents, out of scope, or a request to change something).

## The questions and results files
`run_questions.py` reads a questions file, a JSON list like the sample file (it uses only `id` and `question`):
```json
[{"id": "H01", "question": "..."}]
```
and writes a results file, a JSON list with one object per question:
```json
[{"id": "H01", "question": "...", "answer": "...", "sources": [{"doc": "...", "page": 1}], "dont_know": false}]
```
Check yours with the samples: `python run_questions.py data/questions/sample_questions.json results.json`, then
`python data/score.py data/questions/sample_questions.json results.json`.

## How to start
1. Open every document. Note which clauses the circulars replace, and where the tables are.
2. Answer the 10 sample questions yourself and find the source of each answer.
3. Get a rough version answering the samples, then improve one piece at a time, checking each change with your
   own test set and `score.py`.
