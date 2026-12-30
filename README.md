# NFIT Campus Help Desk

An AI-powered student help desk assistant for **Northfield Institute of Technology (NFIT)**, developed using Python and the Google Gemini API. The system answers student questions related to academic regulations, fee structures, refunds, attendance, and examinations using official institute PDF documents as its knowledge source.

It provides document-grounded answers with exact source filenames and page numbers while handling updated circulars and policy changes.

<<<<<<< HEAD
## demo video
=======
## Demo Video

>>>>>>> 07e646aa599c8533eeafca4406c0c8db6f0afeed
[Watch the demo](https://drive.google.com/file/d/12y-NbHoTeqWmPFv-b3zAnkY_mAQPFzE9/view?usp=sharing)

## Features

- **Document-Grounded Question Answering:** Extracts information from official NFIT academic regulations, fee policies, and circulars.
- **Temporal Override Resolution:** Prioritizes newer circulars over older regulations whenever updated rules are issued.
- **Exact Source Citations:** Provides source document filenames and page numbers for every supported answer.
- **Structured JSON Output:** Returns responses in a consistent JSON format containing:
  - `answer`
  - `sources`
  - `dont_know`
- **Hallucination Prevention:** Avoids generating answers that are not supported by the provided documents.
- **Out-of-Scope Handling:** Declines questions that cannot be answered using the available document collection.
- **Modification Protection:** Refuses requests to modify student records, institutional rules, or official policies.
- **Batch Question Processing:** Processes multiple questions from a JSON file and saves the generated answers into a results file.

## Project Structure

```text
Campus_helpdesk/
│
├── documents/
│   ├── circular_AC-07-2026_attendance.pdf
│   ├── circular_EX-03-2026_examinations.pdf
│   ├── nfit_academic_regulations_r2024.pdf
│   └── nfit_fee_and_refund_policy_2026-27.pdf
│
├── eval/
│   ├── evaluate.py
│   ├── experiments.md
│   └── test_set.json
│
├── Helpdesk/
│   └── pipeline.py
│
├── questions/
│   └── sample_questions.json
│
├── .env.example
├── .gitignore
├── ask.py
├── run_questions.py
├── score.py
├── results.json
├── requirements.txt
└── README.md
```

## Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- pypdf (`PdfReader`)
- Pydantic
- JSON
- Python-dotenv

## Setup and Installation

### 1. Clone or Download the Project

Download the project and open its folder in Visual Studio Code or any Python-supported IDE.

### 2. Install Dependencies

Open the terminal inside the project directory and execute:

```bash
pip install -r requirements.txt
```

### 3. Configure the Gemini API Key

Generate an API key through Google AI Studio.

Create a `.env` file in the project root directory and add:

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Replace `your_api_key_here` with your actual Gemini API key.

**Important:** Ensure that the configured Gemini model is currently available to your API key.

### 4. Ask a Single Question or Run the Batch Script

Ask a single question:

```bash
python ask.py "What is the minimum attendance required?"
```

Or process the full benchmark file:

```bash
python run_questions.py questions/sample_questions.json results.json
```

The system reads the questions, processes them using the document collection, and generates answers.

### 5. View the Results

After successful execution, the generated responses are saved in:

```text
results.json
```

Each response contains the answer, supporting document references, page numbers, and the `dont_know` status.

## Evaluation

The project includes `score.py` to evaluate generated answers against the sample benchmark, plus a custom benchmark in `eval/`.

Score the sample benchmark:

```bash
python score.py questions/sample_questions.json results.json
```

Run the custom test suite:

```bash
python eval/evaluate.py
```

The evaluation produces a score out of **50 points**, based on the implemented evaluation criteria.

## Temporal Override Rules

The system follows chronological precedence when handling updated institutional policies.

| Document | Issue Date | Overrides |
|---|---|---|
| circular_AC-07-2026_attendance.pdf | 2 June 2026 | Clauses 3.1, 3.3 and first sentence of 3.5 |
| circular_EX-03-2026_examinations.pdf | 10 November 2026 | Clauses 7.2 and 7.3 |

The latest applicable circular takes precedence over conflicting information in the older academic regulations.

## Expected Output Format

The system generates structured JSON responses in the following format:

```json
{
  "answer": "Answer based on official institute documents.",
  "sources": [
    {
      "doc": "nfit_academic_regulations_r2024.pdf",
      "page": 12
    }
  ],
  "dont_know": false
}
```

For unsupported or out-of-scope questions, the system returns:

```json
{
  "answer": "The requested information is not available in the provided documents.",
  "sources": [],
  "dont_know": true
}
```

## Project Objective

The main objective of NFIT Campus Help Desk is to provide students with reliable, accurate, and source-supported information about institutional policies and academic regulations.

By combining document-based information retrieval, AI-powered question answering, chronological policy resolution, and structured source citations, the system aims to reduce misinformation and improve access to official academic information.

## Limitations

- Answers are restricted to the available official PDF documents.
- The accuracy of responses depends on document quality and extraction.
- The system does not replace official administrative decisions.
- A valid and accessible Google Gemini API key is required.
- Model availability and API usage are subject to Google's service conditions.

## Author

**NFIT Campus Help Desk**

AI-Powered Document-Grounded Student Support System.
