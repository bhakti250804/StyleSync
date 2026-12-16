"""
Phase 5: Model Evaluation Module for StyleSync.

Evaluates the saved MobileNetV2 model on the unseen test split (test.csv),
prints and saves accuracy, precision, recall, F1-score, and plots a confusion matrix.
"""

import json
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

from config.settings import (
    BASE_DIR,
    BATCH_SIZE,
    CLASS_INDICES_PATH,
    CONFUSION_MATRIX_PATH,
    EVALUATION_REPORT_PATH,
    MODEL_PATH,
    REPORTS_DIR,
    SPLITS_DIR,
)

os.environ.setdefault("KERAS_HOME", str(BASE_DIR / ".keras_cache"))

import tensorflow as tf  # noqa: E402

from src.preprocessing import build_tf_dataset  # noqa: E402


def load_class_names(class_indices_path: Path = CLASS_INDICES_PATH) -> list[str]:
    """Load class names ordered by their integer label index (0 to N-1)."""
    with open(class_indices_path, mode="r", encoding="utf-8") as f:
        class_to_idx = json.load(f)
    idx_to_class = {idx: name for name, idx in class_to_idx.items()}
    return [idx_to_class[i] for i in range(len(idx_to_class))]


def plot_confusion_matrix(cm: np.ndarray, class_names: list[str], save_path: Path) -> None:
    """Plot and save a confusion matrix heatmap."""
    fig, ax = plt.subplots(figsize=(12, 10))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=class_names,
        yticklabels=class_names,
        ax=ax,
    )
    ax.set_title("StyleSync MobileNetV2 – Test Set Confusion Matrix")
    ax.set_xlabel("Predicted Label")
    ax.set_ylabel("True Label")
    plt.xticks(rotation=45, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close(fig)


def evaluate_model() -> dict:
    """Evaluate the saved model on test.csv and save metrics and confusion matrix."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    class_names = load_class_names()
    model = tf.keras.models.load_model(MODEL_PATH)
    test_ds = build_tf_dataset(SPLITS_DIR / "test.csv", batch_size=BATCH_SIZE, is_training=False)

    # Collect ground-truth labels directly from the dataset batches to guarantee exact alignment
    y_true_list = []
    for _, labels in test_ds:
        y_true_list.append(labels.numpy())
    y_true = np.concatenate(y_true_list, axis=0)

    # Predict probabilities and convert to class indices
    y_prob = model.predict(test_ds, verbose=1)
    y_pred = np.argmax(y_prob, axis=1)

    test_accuracy = float(accuracy_score(y_true, y_pred))
    report_text = classification_report(y_true, y_pred, target_names=class_names, digits=4)
    report_dict = classification_report(y_true, y_pred, target_names=class_names, output_dict=True)

    cm = confusion_matrix(y_true, y_pred)
    plot_confusion_matrix(cm, class_names, CONFUSION_MATRIX_PATH)

    # Rank classes by F1-score to highlight weakest classes
    per_class_f1 = {
        name: round(float(report_dict[name]["f1-score"]), 4)
        for name in class_names
    }
    lowest_f1_classes = sorted(per_class_f1.items(), key=lambda item: item[1])[:5]

    summary = {
        "test_samples": int(len(y_true)),
        "test_accuracy": round(test_accuracy, 4),
        "macro_avg": {k: round(float(v), 4) for k, v in report_dict["macro avg"].items()},
        "weighted_avg": {k: round(float(v), 4) for k, v in report_dict["weighted avg"].items()},
        "per_class_metrics": {
            name: {
                "precision": round(float(report_dict[name]["precision"]), 4),
                "recall": round(float(report_dict[name]["recall"]), 4),
                "f1_score": round(float(report_dict[name]["f1-score"]), 4),
                "support": int(report_dict[name]["support"]),
            }
            for name in class_names
        },
        "lowest_performing_classes_by_f1": [
            {"class": name, "f1_score": score} for name, score in lowest_f1_classes
        ],
        "confusion_matrix_saved_to": CONFUSION_MATRIX_PATH.relative_to(BASE_DIR).as_posix(),
    }

    with open(EVALUATION_REPORT_PATH, mode="w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("\n=== Classification Report (Test Set) ===")
    print(report_text)
    return summary


if __name__ == "__main__":
    results = evaluate_model()
    print("=== StyleSync Phase 5: Evaluation Summary ===")
    print(f"Test Accuracy: {results['test_accuracy']:.4f}")
    print("Lowest performing classes (F1):", results["lowest_performing_classes_by_f1"])
