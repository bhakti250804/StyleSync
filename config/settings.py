"""
Central configuration for StyleSync.
All paths are relative to the StyleSync project root so the project stays portable.
"""

from pathlib import Path

# Project root directory (StyleSync/)
BASE_DIR = Path(__file__).resolve().parent.parent

# Original dataset paths (never modified)
RAW_CSV_PATH = BASE_DIR / "styles.csv"
IMAGES_DIR = BASE_DIR / "images"

# Processed data paths
PROCESSED_DIR = BASE_DIR / "data" / "processed"
CLEANED_CSV_PATH = PROCESSED_DIR / "styles_cleaned.csv"
QUALITY_REPORT_PATH = PROCESSED_DIR / "data_quality_report.json"
SPLITS_DIR = PROCESSED_DIR / "splits"

# Model and mapping artifacts
MODELS_DIR = BASE_DIR / "models"
CLASS_INDICES_PATH = MODELS_DIR / "class_indices.json"
MODEL_PATH = MODELS_DIR / "stylesync_mobilenetv2.keras"

# Recommendation rules configuration
COMPATIBILITY_RULES_PATH = BASE_DIR / "config" / "compatibility_rules.json"

# Training reports and plots
REPORTS_DIR = BASE_DIR / "reports"
TRAINING_PLOT_PATH = REPORTS_DIR / "training_history.png"
TRAINING_HISTORY_PATH = REPORTS_DIR / "training_history.json"
CONFUSION_MATRIX_PATH = REPORTS_DIR / "confusion_matrix.png"
EVALUATION_REPORT_PATH = REPORTS_DIR / "evaluation_report.json"

# Image preprocessing and splitting settings
IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32
RANDOM_SEED = 42
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15

# Model training settings
EPOCHS = 10
LEARNING_RATE = 1e-3

# FastAPI inference and upload settings
CONFIDENCE_THRESHOLD = 0.45
MAX_UPLOAD_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

# Categories to keep in the cleaned fashion catalog
ALLOWED_MASTER_CATEGORIES = ["Apparel", "Footwear", "Accessories"]

# Non-outfit subcategories to exclude from recommendations and training
EXCLUDED_SUBCATEGORIES = [
    "Innerwear",
    "Loungewear and Nightwear",
    "Socks",
    "Shoe Accessories",
    "Sports Accessories",
    "Water Bottle",
    "Umbrellas",
    "Perfumes",
]

# Option A: Core clothing, footwear, and accessory categories for MobileNetV2 classification
CLASSIFIER_CATEGORIES = [
    "Tshirts",
    "Shirts",
    "Tops",
    "Kurtas",
    "Jeans",
    "Trousers",
    "Shorts",
    "Dresses",
    "Jackets",
    "Casual Shoes",
    "Sports Shoes",
    "Heels",
    "Handbags",
    "Watches",
]
