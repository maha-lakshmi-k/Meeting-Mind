import json
from extract import extract_meeting_info

# Tiny starter eval set: each item has a transcript and ground-truth action-item phrases
SAMPLE_EVAL_SET = [
    {
        "transcript": (
            "Pallavi will make the slides by Friday. We decided to use Streamlit. "
            "Joshna needs to test Whisper on a short clip. Who is handling the report?"
        ),
        "expected_actions": [
            "make the slides",
            "test Whisper",
        ],
    },
    {
        "transcript": (
            "Pujitha must submit the dataset before Monday. The team agreed on the schema. "
            "Maha will record the demo video tomorrow."
        ),
        "expected_actions": [
            "submit the dataset",
            "record the demo video",
        ],
    },
]


def _prf(tp: int, fp: int, fn: int) -> tuple[float, float, float]:
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    return precision, recall, f1


def evaluate_rule_baseline(dataset: list[dict]) -> dict:
    tp = fp = fn = 0
    for row in dataset:
        pred = extract_meeting_info(row["transcript"])
        pred_tasks = [item["task"].lower() for item in pred["action_items"]]
        expected = [e.lower() for e in row["expected_actions"]]

        matched_expected = set()
        for p in pred_tasks:
            hit = False
            for idx, e in enumerate(expected):
                if e in p or p in e:
                    hit = True
                    matched_expected.add(idx)
            if hit:
                tp += 1
            else:
                fp += 1
        fn += len(expected) - len(matched_expected)

    p, r, f1 = _prf(tp, fp, fn)
    return {"model": "Rule Baseline (extract.py)", "precision": p, "recall": r, "f1": f1}


def evaluate_transformer_placeholder(dataset: list[dict]) -> dict:
    """
    Swap in a Hugging Face model (e.g., transformers pipeline) once you have
    labeled 20-50 sentences, or keep this stub clearly labeled as 'Pending'.
    """
    return {
        "model": "Transformer (stub - add HF model)",
        "precision": 0.0,
        "recall": 0.0,
        "f1": 0.0,
    }


def main() -> None:
    rows = [
        evaluate_rule_baseline(SAMPLE_EVAL_SET),
        evaluate_transformer_placeholder(SAMPLE_EVAL_SET),
    ]
    print("| Model | Precision | Recall | F1 |")
    print("| --- | --- | --- | --- |")
    for r in rows:
        print(f"| {r['model']} | {r['precision']:.2f} | {r['recall']:.2f} | {r['f1']:.2f} |")
    with open("eval_results.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)


if __name__ == "__main__":
    main()