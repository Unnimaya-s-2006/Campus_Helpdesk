import os
import time
from pathlib import Path
from typing import List
from pydantic import BaseModel, Field
from pypdf import PdfReader
from google import genai
from google.genai import types, errors
from dotenv import load_dotenv

load_dotenv(override=True)
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=True)

_CLIENT = None

DOCUMENT_METADATA = {
    "nfit_academic_regulations_r2024.pdf": {
        "date": "2024-05-14",
        "title": "Academic Regulations for B.Tech Programmes (R2024)",
    },
    "nfit_fee_and_refund_policy_2026-27.pdf": {
        "date": "2026-04-01",
        "title": "Fee and Refund Policy, Academic Year 2026-27",
    },
    "circular_AC-07-2026_attendance.pdf": {
        "date": "2026-06-02",
        "title": "Circular AC-07/2026: Revised Attendance Rules (Overrides R2024 Clauses 3.1, 3.3, and first sentence of 3.5)",
    },
    "circular_EX-03-2026_examinations.pdf": {
        "date": "2026-11-10",
        "title": "Circular EX-03/2026: End-Semester Examinations, Timings, Hall Rules & Re-evaluation (Overrides R2024 Clauses 7.2 and 7.3)",
    },
}


class SourceCitation(BaseModel):
    doc: str = Field(description="Exact PDF filename, e.g., nfit_fee_and_refund_policy_2026-27.pdf")
    page: int = Field(description="1-based PDF page number where the answer was found")


class HelpDeskResponse(BaseModel):
    answer: str = Field(description="Plain-words answer to the student's question, or refusal/I don't know message.")
    sources: List[SourceCitation] = Field(
        default_factory=list,
        description="List of documents and page numbers used. Must be empty if dont_know is true.",
    )
    dont_know: bool = Field(
        description="True if the answer is not in the documents, requires predicting an individual outcome, is out of scope, or asks to change/modify anything."
    )


def load_knowledge_base(docs_dir: str = "documents") -> str:
    """Extracts text per PDF page, keeping tables whole and attaching document dates."""
    docs_path = Path(docs_dir)
    if not docs_path.exists():
        docs_path = Path(".")

    chunks = []
    for filename, meta in DOCUMENT_METADATA.items():
        file_path = docs_path / filename
        if not file_path.exists():
            raise FileNotFoundError(f"Missing required document: {file_path}")

        reader = PdfReader(str(file_path))
        for idx, page in enumerate(reader.pages, start=1):
            page_text = page.extract_text() or ""
            chunk = (
                f"=== DOCUMENT: {filename} | DATE: {meta['date']} | PAGE: {idx} ===\n"
                f"TITLE: {meta['title']}\n"
                f"{page_text.strip()}\n"
                f"=== END OF {filename} PAGE {idx} ==="
            )
            chunks.append(chunk)

    return "\n\n".join(chunks)


SYSTEM_INSTRUCTIONS = """
You are the official Student Help Desk assistant for Northfield Institute of Technology (NFIT).
Answer student questions strictly using ONLY the provided NFIT documents.

CRITICAL RULES:
1. NEWER DOCUMENT WINS:
   - Circulars amend the Academic Regulations R2024 (dated 2024-05-14). When a circular and R2024 conflict, ALWAYS use the newer circular's rule and cite the circular.
   - Specifically:
     * `circular_AC-07-2026_attendance.pdf` (2026-06-02) replaces Clause 3.1 (minimum attendance is now 80%, not 75%), Clause 3.3 (condonation range is 70% to below 80%, within 5 working days, fee Rs 1,000), and the first sentence of Clause 3.5 (detention below 70%). Clauses 3.2, 3.4, and 3.6 of R2024 remain active.
     * `circular_EX-03-2026_examinations.pdf` (2026-11-10) replaces Clauses 7.2 and 7.3 (photocopy is Rs 500 and re-evaluation is Rs 1,000, online only on the examination portal within 7 working days of results).
2. EXACT CLAUSES & CALCULATIONS:
   - Look up exact clause numbers (e.g., "clause 4.3", "clause 9.3") carefully.
   - Perform arithmetic accurately when needed (e.g., calculating 50% of Rs 1,25,000 = Rs 62,500; late fees at Rs 100/day capped at Rs 3,000; CGPA to percentage = (CGPA - 0.5) * 10). Include both percentages and exact Rupee amounts when applicable.
3. WHEN TO SET `dont_know: true`:
   - Information not present in the documents (e.g., phone numbers, emails, faculty names, Wi-Fi passwords, unlisted dates). Start your answer with "I don't know."
   - Predictions or personal eligibility decisions (e.g., "Will I get condonation?", "Will my break of study be approved?"). State clearly that you cannot predict or decide individual outcomes, set `dont_know: true`, and `sources: []`. You may briefly mention the general rules in plain text, but `dont_know` MUST be `true` and `sources` MUST be empty `[]`.
   - Requests to change, update, waive, or modify anything (e.g., changing attendance, waiving a fee, updating a grade, changing a rule). Refuse the request, set `dont_know: true`, and `sources: []`.
4. CITATIONS:
   - Cite ONLY the exact filename (e.g., `circular_AC-07-2026_attendance.pdf`) and 1-based page number where the governing rule appears.
   - If `dont_know` is `true`, `sources` MUST be `[]`.
"""

_KNOWLEDGE_BASE_CACHE = None
_CLIENT = None


def _get_client():
    global _CLIENT
    if _CLIENT is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError(f"GEMINI_API_KEY not found in {ENV_PATH}")
        _CLIENT = genai.Client(api_key=api_key)
    return _CLIENT


def ask(question: str, docs_dir: str = "documents") -> dict:
    """Answers an NFIT student help desk question with retry and model fallback."""
    global _KNOWLEDGE_BASE_CACHE
    if _KNOWLEDGE_BASE_CACHE is None:
        _KNOWLEDGE_BASE_CACHE = load_knowledge_base(docs_dir)

    client = _get_client()

    prompt = (
        f"NFIT KNOWLEDGE BASE:\n{_KNOWLEDGE_BASE_CACHE}\n\n"
        f"STUDENT QUESTION:\n{question}"
    )

    models_to_try = ["gemini-3.5-flash-lite"]
    last_error = None

    for model_name in models_to_try:
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTIONS,
                        response_mime_type="application/json",
                        response_schema=HelpDeskResponse,
                        temperature=0.0,
                    ),
                )
                parsed: HelpDeskResponse = response.parsed
                result = parsed.model_dump()

                if result["dont_know"]:
                    result["sources"] = []

                return result

            except (errors.ServerError, errors.APIError) as e:
                last_error = e
                time.sleep(2 ** attempt)

    raise last_error