"""
Phase 3: Image Preprocessing and Dataset Splitting Module for StyleSync.

Responsibilities:
  1. Filter styles_cleaned.csv to the 14 Option A classifier categories.
  2. Create reproducible, stratified train / validation / test CSV splits (no file duplication).
  3. Save the class-to-index mapping (models/class_indices.json).
  4. Provide clean TensorFlow (tf.data) and Pillow preprocessing functions for 224x224 RGB images
     using MobileNetV2's preprocess_input.
"""

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight

from config.settings import (
    BASE_DIR,
    BATCH_SIZE,
    CLASS_INDICES_PATH,
    CLASSIFIER_CATEGORIES,
    CLEANED_CSV_PATH,
    IMAGE_SIZE,
    MODELS_DIR,
    RANDOM_SEED,
    SPLITS_DIR,
    TEST_RATIO,
    VAL_RATIO,
)

# Keep Keras cache inside the project directory so imports work cleanly in restricted environments
os.environ.setdefault("KERAS_HOME", str(BASE_DIR / ".keras_cache"))

import tensorflow as tf  # noqa: E402
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input  # noqa: E402


def create_splits_and_mapping() -> dict:
    """
    Create stratified train (70%), validation (15%), and test (15%) splits
    from styles_cleaned.csv without duplicating image files.
    """
    SPLITS_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(CLEANED_CSV_PATH)
    df = df[df["articleType"].isin(CLASSIFIER_CATEGORIES)].copy()

    # Sort category names alphabetically for a deterministic label mapping
    classes = sorted(df["articleType"].unique().tolist())
    class_to_idx = {label_name: idx for idx, label_name in enumerate(classes)}
    df["label"] = df["articleType"].map(class_to_idx)

    # First split: train (70%) vs temp (30%)
    train_df, temp_df = train_test_split(
        df,
        test_size=(VAL_RATIO + TEST_RATIO),
        stratify=df["label"],
        random_state=RANDOM_SEED,
    )

    # Second split: split temp equally into validation (15%) and test (15%)
    relative_test_size = TEST_RATIO / (VAL_RATIO + TEST_RATIO)
    val_df, test_df = train_test_split(
        temp_df,
        test_size=relative_test_size,
        stratify=temp_df["label"],
        random_state=RANDOM_SEED,
    )

    # Verify zero ID overlap (no data leakage)
    train_ids = set(train_df["id"])
    val_ids = set(val_df["id"])
    test_ids = set(test_df["id"])
    assert train_ids.isdisjoint(val_ids), "Data leakage between train and val!"
    assert train_ids.isdisjoint(test_ids), "Data leakage between train and test!"
    assert val_ids.isdisjoint(test_ids), "Data leakage between val and test!"

    # Save CSV splits
    train_df.to_csv(SPLITS_DIR / "train.csv", index=False)
    val_df.to_csv(SPLITS_DIR / "val.csv", index=False)
    test_df.to_csv(SPLITS_DIR / "test.csv", index=False)

    # Save class_indices mapping
    with open(CLASS_INDICES_PATH, mode="w", encoding="utf-8") as f:
        json.dump(class_to_idx, f, indent=2)

    return {
        "num_classes": len(classes),
        "classes": class_to_idx,
        "total_samples": len(df),
        "train_samples": len(train_df),
        "val_samples": len(val_df),
        "test_samples": len(test_df),
    }


def get_class_weights(train_csv_path: Path = SPLITS_DIR / "train.csv") -> dict[int, float]:
    """Compute balanced class weights from the training split to handle class imbalance."""
    train_df = pd.read_csv(train_csv_path)
    labels = train_df["label"].to_numpy()
    unique_classes = np.sort(train_df["label"].unique())
    weights = compute_class_weight(
        class_weight="balanced",
        classes=unique_classes,
        y=labels,
    )
    return {int(cls): float(w) for cls, w in zip(unique_classes, weights)}


def _load_and_preprocess_tf(file_path: tf.Tensor, label: tf.Tensor) -> tuple[tf.Tensor, tf.Tensor]:
    """Read an image path, decode as 3-channel RGB, resize to 224x224, and apply MobileNetV2 scaling."""
    image_bytes = tf.io.read_file(file_path)
    # channels=3 ensures grayscale ('L') images are automatically converted to RGB
    image = tf.io.decode_jpeg(image_bytes, channels=3)
    image = tf.image.resize(image, IMAGE_SIZE)
    image = tf.cast(image, tf.float32)
    image = preprocess_input(image)
    return image, label


def build_tf_dataset(
    csv_path: Path,
    batch_size: int = BATCH_SIZE,
    is_training: bool = False,
) -> tf.data.Dataset:
    """Create a tf.data.Dataset pipeline from one of the split CSV files."""
    df = pd.read_csv(csv_path)
    # Resolve relative image_path values against StyleSync BASE_DIR
    full_paths = [str(BASE_DIR / rel_path) for rel_path in df["image_path"]]
    labels = df["label"].astype("int32").tolist()

    dataset = tf.data.Dataset.from_tensor_slices((full_paths, labels))
    if is_training:
        dataset = dataset.shuffle(buffer_size=len(df), seed=RANDOM_SEED, reshuffle_each_iteration=True)

    dataset = dataset.map(_load_and_preprocess_tf, num_parallel_calls=tf.data.AUTOTUNE)
    dataset = dataset.batch(batch_size)
    dataset = dataset.prefetch(buffer_size=tf.data.AUTOTUNE)
    return dataset


def preprocess_pil_image(image: Image.Image) -> np.ndarray:
    """
    Preprocess a single PIL image (used during evaluation or FastAPI inference).
    Returns a float32 NumPy array of shape (224, 224, 3) scaled for MobileNetV2.
    """
    rgb_image = image.convert("RGB")
    resized_image = rgb_image.resize(IMAGE_SIZE, Image.Resampling.BILINEAR)
    img_array = np.asarray(resized_image, dtype=np.float32)
    return preprocess_input(img_array)


if __name__ == "__main__":
    info = create_splits_and_mapping()
    print("=== StyleSync Phase 3: Split & Mapping Summary ===")
    print(json.dumps(info, indent=2))

    weights = get_class_weights()
    print("\nComputed balanced class weights (sample first 5):", dict(list(weights.items())[:5]))

    # Smoke-test the tf.data pipeline on one training batch
    train_ds = build_tf_dataset(SPLITS_DIR / "train.csv", batch_size=BATCH_SIZE, is_training=True)
    for batch_images, batch_labels in train_ds.take(1):
        print("\nSample training batch shape:", batch_images.shape)
        print("Sample training batch dtype:", batch_images.dtype)
        print(
            "Pixel value range:",
            float(tf.reduce_min(batch_images)),
            "to",
            float(tf.reduce_max(batch_images)),
        )
        print("Sample labels shape:", batch_labels.shape)

    # Smoke-test single PIL preprocessing on the first training image
    sample_train = pd.read_csv(SPLITS_DIR / "train.csv").iloc[0]
    with Image.open(BASE_DIR / sample_train["image_path"]) as pil_img:
        arr = preprocess_pil_image(pil_img)
    print("\nSingle PIL preprocessed array shape:", arr.shape, "dtype:", arr.dtype)
