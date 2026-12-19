import json
import sys
from pathlib import Path
from Helpdesk.pipeline import ask


def main():
    if len(sys.argv) != 3:
        print("Usage: python run_questions.py <questions.json> <results.json>")
        sys.exit(1)

    questions_path = Path(sys.argv[1])
    results_path = Path(sys.argv[2])

    with open(questions_path, "r", encoding="utf-8") as f:
        questions = json.load(f)

    results = []
    for item in questions:
        qid = item["id"]
        qtext = item["question"]
        print(f"Processing [{qid}]: {qtext}")

        reply = ask(qtext)
        results.append(
            {
                "id": qid,
                "question": qtext,
                "answer": reply["answer"],
                "sources": reply["sources"],
                "dont_know": reply["dont_know"],
            }
        )

    results_path.parent.mkdir(parents=True, exist_ok=True)
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\nSaved {len(results)} results to {results_path}")


if __name__ == "__main__":
    main()