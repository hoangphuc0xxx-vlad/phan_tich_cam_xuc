import json
from collections import Counter
from pathlib import Path

from dotenv import load_dotenv

from app.gemini_service import analyze
from app.schemas import AnalyzeRequest


ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


def main():
    records = [json.loads(line) for line in (ROOT / "data" / "evaluation.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    totals = Counter()
    correct = Counter()
    for index, row in enumerate(records, 1):
        prediction = analyze(AnalyzeRequest(text=row["text"], context=row["context"]))
        group = "nghĩa bóng" if row["figurative"] else "văn bản thường"
        totals[group] += 1
        correct[group] += prediction.label == row["label"]
        mark = "✓" if prediction.label == row["label"] else "✗"
        print(f"{index:02d} {mark} mong đợi={row['label']} dự đoán={prediction.label} | {row['text'][:60]}")
    for group in totals:
        print(f"{group}: {correct[group]}/{totals[group]} = {correct[group] / totals[group]:.1%}")
    print(f"Tổng: {sum(correct.values())}/{sum(totals.values())} = {sum(correct.values()) / sum(totals.values()):.1%}")


if __name__ == "__main__":
    main()
