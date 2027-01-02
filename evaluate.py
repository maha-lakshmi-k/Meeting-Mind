import json
import re

from extract import extract_meeting_info

SAMPLE_EVAL_SET = [
    {
        "transcript": (
            "Pallavi will make the slides by Friday. We decided to use Streamlit. "
            "Joshna needs to test Whisper on a short clip. Who is handling the report?"
        ),
        "expected_actions": ["make the slides", "test Whisper"],
    },
    {
        "transcript": (
            "Pujitha must submit the dataset before Monday. The team agreed on the schema. "
            "Maha will record the demo video tomorrow."
        ),
        "expected_actions": ["submit the dataset", "record the demo video"],
    },
]


def words(text):
    return set(re.findall(r"\w+", text.lower())) - {"the", "a", "an", "to"}


def evaluate(dataset):
    tp = fp = fn = 0
    for row in dataset:
        predicted = [t["task"] for t in extract_meeting_info(row["transcript"])["action_items"]]
        expected = row["expected_actions"]
        matched = set()
        for p in predicted:
            hits = {i for i, e in enumerate(expected) if words(e) <= words(p)}
            matched |= hits
            if hits:
                tp += 1
            else:
                fp += 1
        fn += len(expected) - len(matched)

    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"model": "Groq LLM (gpt-oss-120b)", "precision": precision, "recall": recall, "f1": f1}


def main():
    rows = [evaluate(SAMPLE_EVAL_SET)]
    print("| Model | Precision | Recall | F1 |")
    print("| --- | --- | --- | --- |")
    for r in rows:
        print(f"| {r['model']} | {r['precision']:.2f} | {r['recall']:.2f} | {r['f1']:.2f} |")
    with open("eval_results.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)


if __name__ == "__main__":
    main()