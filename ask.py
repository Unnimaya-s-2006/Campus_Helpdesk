import json
import sys
from Helpdesk.pipeline import ask


def main():
    if len(sys.argv) < 2:
        print("Usage: python ask.py \"your question\"")
        sys.exit(1)

    question = " ".join(sys.argv[1:])
    result = ask(question)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
