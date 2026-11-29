"""NLP performance evaluation against the administrator-maintained sample set."""

import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

from chatbot.engine import get_engine
from models.evaluation import list_samples
from models.faq import list_faqs


def run_evaluation():
    samples = list_samples()
    if not samples:
        return {"has_data": False, "samples": 0}

    engine = get_engine()
    labels = {faq["id"]: faq["question"] for faq in list_faqs()}
    label_ids = sorted(labels.keys())

    y_true, y_pred, confidences, fallbacks = [], [], [], []
    details = []

    for sample in samples:
        result = engine.match(sample["query_text"])
        predicted = result.faq_id if result.matched else None
        y_true.append(sample["expected_faq_id"])
        y_pred.append(predicted)
        confidences.append(result.confidence)
        fallbacks.append(1 if not result.matched else 0)
        details.append({
            "query": sample["query_text"],
            "expected": labels.get(sample["expected_faq_id"], "-"),
            "predicted": labels.get(predicted, "No match"),
            "confidence": result.confidence,
            "correct": predicted == sample["expected_faq_id"],
        })

    y_true_array = np.array(y_true)
    y_pred_array = np.array([value if value is not None else -1 for value in y_pred])

    accuracy = float(accuracy_score(y_true_array, y_pred_array))
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true_array, y_pred_array, average="macro", zero_division=0)
    w_precision, w_recall, w_f1, _ = precision_recall_fscore_support(
        y_true_array, y_pred_array, average="weighted", zero_division=0)

    per_class_rows = []
    for faq_id in label_ids:
        class_precision, class_recall, class_f1, support = precision_recall_fscore_support(
            y_true_array, y_pred_array, labels=[faq_id], average=None, zero_division=0)
        if support[0] == 0:
            continue
        per_class_rows.append({
            "faq": labels[faq_id],
            "precision": round(float(class_precision[0]), 4),
            "recall": round(float(class_recall[0]), 4),
            "f1": round(float(class_f1[0]), 4),
            "support": int(support[0]),
        })

    return {
        "has_data": True,
        "samples": len(samples),
        "accuracy": round(accuracy, 4),
        "precision_macro": round(float(precision), 4),
        "recall_macro": round(float(recall), 4),
        "f1_macro": round(float(f1), 4),
        "precision_weighted": round(float(w_precision), 4),
        "recall_weighted": round(float(w_recall), 4),
        "f1_weighted": round(float(w_f1), 4),
        "average_confidence": round(float(np.mean(confidences)), 4),
        "fallback_rate": round(float(np.mean(fallbacks) * 100), 2),
        "per_class": per_class_rows,
        "details": details,
    }