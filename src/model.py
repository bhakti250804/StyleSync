"""
Phase 4: MobileNetV2 Transfer Learning Model Module for StyleSync.

Builds, trains, plots, and saves a clothing image classifier using pretrained
MobileNetV2 (ImageNet weights) with a custom classification head.
"""

import json
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Use non-interactive backend for saving plots safely
import matplotlib.pyplot as plt

from config.settings import (
    BASE_DIR,
    BATCH_SIZE,
    CLASS_INDICES_PATH,
    EPOCHS,
    IMAGE_SIZE,
    LEARNING_RATE,
    MODEL_PATH,
    MODELS_DIR,
    REPORTS_DIR,
    SPLITS_DIR,
    TRAINING_HISTORY_PATH,
    TRAINING_PLOT_PATH,
)

# Keep Keras cache inside the project directory
os.environ.setdefault("KERAS_HOME", str(BASE_DIR / ".keras_cache"))

import tensorflow as tf  # noqa: E402
from tensorflow.keras import layers, models  # noqa: E402
from tensorflow.keras.applications import MobileNetV2  # noqa: E402
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint  # noqa: E402

from src.preprocessing import build_tf_dataset, get_class_weights  # noqa: E402


def build_mobilenetv2_model(num_classes: int) -> tf.keras.Model:
    """
    Build a Transfer Learning model with a frozen MobileNetV2 base
    and a custom classification head.
    """
    # Load MobileNetV2 pretrained on ImageNet without its original 1000-class head
    base_model = MobileNetV2(
        weights="imagenet",
        include_top=False,
        input_shape=(IMAGE_SIZE[0], IMAGE_SIZE[1], 3),
    )
    # Freeze base layers so pretrained visual features are preserved during initial training
    base_model.trainable = False

    inputs = layers.Input(shape=(IMAGE_SIZE[0], IMAGE_SIZE[1], 3))
    # Light horizontal flip augmentation (automatically active only during training)
    x = layers.RandomFlip("horizontal")(inputs)
    # training=False keeps MobileNetV2 BatchNormalization layers in inference mode
    x = base_model(x, training=False)

    # Custom classification head
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(128, activation="relu")(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(num_classes, activation="softmax")(x)

    model = models.Model(inputs=inputs, outputs=outputs, name="StyleSync_MobileNetV2")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def plot_training_history(history_dict: dict, save_path: Path) -> None:
    """Plot training vs. validation accuracy and loss curves and save as a PNG."""
    epochs_range = range(1, len(history_dict["accuracy"]) + 1)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

    # Accuracy subplot
    axes[0].plot(epochs_range, history_dict["accuracy"], marker="o", label="Train Accuracy")
    axes[0].plot(epochs_range, history_dict["val_accuracy"], marker="o", label="Val Accuracy")
    axes[0].set_title("Training and Validation Accuracy")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Accuracy")
    axes[0].legend()
    axes[0].grid(True, linestyle="--", alpha=0.5)

    # Loss subplot
    axes[1].plot(epochs_range, history_dict["loss"], marker="o", label="Train Loss")
    axes[1].plot(epochs_range, history_dict["val_loss"], marker="o", label="Val Loss")
    axes[1].set_title("Training and Validation Loss")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Loss")
    axes[1].legend()
    axes[1].grid(True, linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close(fig)


def train_model(epochs: int = EPOCHS) -> dict:
    """Train the MobileNetV2 classifier, save the best model, and plot history."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    # Load class mapping generated in Phase 3
    with open(CLASS_INDICES_PATH, mode="r", encoding="utf-8") as f:
        class_indices = json.load(f)
    num_classes = len(class_indices)

    # Build train and validation datasets
    train_ds = build_tf_dataset(SPLITS_DIR / "train.csv", batch_size=BATCH_SIZE, is_training=True)
    val_ds = build_tf_dataset(SPLITS_DIR / "val.csv", batch_size=BATCH_SIZE, is_training=False)

    # Balanced class weights to handle dataset imbalance
    class_weights = get_class_weights()

    model = build_mobilenetv2_model(num_classes=num_classes)
    model.summary()

    callbacks = [
        EarlyStopping(
            monitor="val_loss",
            patience=3,
            restore_best_weights=True,
            verbose=1,
        ),
        ModelCheckpoint(
            filepath=str(MODEL_PATH),
            monitor="val_loss",
            save_best_only=True,
            verbose=1,
        ),
    ]

    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=epochs,
        class_weight=class_weights,
        callbacks=callbacks,
    )

    history_dict = {k: [float(v) for v in vals] for k, vals in history.history.items()}
    with open(TRAINING_HISTORY_PATH, mode="w", encoding="utf-8") as f:
        json.dump(history_dict, f, indent=2)

    plot_training_history(history_dict, TRAINING_PLOT_PATH)

    best_epoch_idx = int(min(range(len(history_dict["val_loss"])), key=lambda i: history_dict["val_loss"][i]))
    return {
        "epochs_ran": len(history_dict["loss"]),
        "best_epoch": best_epoch_idx + 1,
        "best_val_loss": history_dict["val_loss"][best_epoch_idx],
        "best_val_accuracy": history_dict["val_accuracy"][best_epoch_idx],
        "model_saved_to": MODEL_PATH.relative_to(BASE_DIR).as_posix(),
        "plot_saved_to": TRAINING_PLOT_PATH.relative_to(BASE_DIR).as_posix(),
    }


if __name__ == "__main__":
    results = train_model()
    print("\n=== StyleSync Phase 4: Training Summary ===")
    print(json.dumps(results, indent=2))
