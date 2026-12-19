import json
import sys
from pathlib import Path

# Add root Campus_helpdesk folder to path so it imports your existing helpdesk.py and score.py
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from Helpdesk.pipeline import ask
from score import score


def main():
    test_path = ROOT_DIR / "eval" / "test_set.json"
    questions = json.loads(test_path.read_text(encoding="utf-8"))

    results = []
    for item in questions:
        print(f"Evaluating [{item['id']}]: {item['question']}")
        reply = ask(item["question"])
        results.append(
            {
                "id": item["id"],
                "question": item["question"],
                "answer": reply["answer"],
                "sources": reply["sources"],
                "dont_know": reply["dont_know"],
            }
        )

    rows, points = score(questions, results)
    print("\n--- Per-Question Breakdown ---")
    for row in rows:
        print(row)

    print("\n--- Custom Test Set Score ---")
    for name, value in points.items():
        print(f"{name}: {value:.1f}")


if __name__ == "__main__":
    main()