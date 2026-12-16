"""
Phase 2: Data Cleaning Module for StyleSync.

Reads the raw styles.csv and validates image files without modifying the original dataset.
Outputs:
  - data/processed/styles_cleaned.csv
  - data/processed/data_quality_report.json
"""

import csv
import json
from pathlib import Path

import pandas as pd
from PIL import Image

from config.settings import (
    ALLOWED_MASTER_CATEGORIES,
    BASE_DIR,
    CLEANED_CSV_PATH,
    CLASSIFIER_CATEGORIES,
    EXCLUDED_SUBCATEGORIES,
    IMAGES_DIR,
    PROCESSED_DIR,
    QUALITY_REPORT_PATH,
    RAW_CSV_PATH,
)


def load_raw_csv(csv_path: Path) -> tuple[pd.DataFrame, int]:
    """
    Read styles.csv safely.
    Some rows contain extra unescaped commas inside productDisplayName.
    When a row has more than 10 fields, join the extra parts back into productDisplayName.
    """
    rows = []
    repaired_rows = 0

    with open(csv_path, mode="r", encoding="utf-8", errors="replace") as f:
        reader = csv.reader(f)
        header = next(reader)
        expected_cols = len(header)

        for raw_row in reader:
            if len(raw_row) < expected_cols:
                continue
            if len(raw_row) > expected_cols:
                # Rejoin extra comma-split pieces into the last column (productDisplayName)
                fixed_row = raw_row[: expected_cols - 1] + [",".join(raw_row[expected_cols - 1 :])]
                rows.append(fixed_row)
                repaired_rows += 1
            else:
                rows.append(raw_row)

    df = pd.DataFrame(rows, columns=header)
    return df, repaired_rows


def is_valid_image(image_path: Path) -> bool:
    """Return True if the file exists, is non-empty, and can be opened cleanly by Pillow."""
    if not image_path.is_file() or image_path.stat().st_size == 0:
        return False
    try:
        with Image.open(image_path) as img:
            img.verify()
        return True
    except Exception:
        return False


def clean_dataset() -> dict:
    """Run the full Phase 2 cleaning pipeline and return the data-quality report."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load raw CSV
    df, repaired_rows = load_raw_csv(RAW_CSV_PATH)
    raw_count = len(df)

    # 2. Clean text columns (convert empty strings to NA, strip extra spaces)
    text_columns = [
        "gender",
        "masterCategory",
        "subCategory",
        "articleType",
        "baseColour",
        "season",
        "usage",
        "productDisplayName",
    ]
    for col in text_columns:
        df[col] = df[col].astype(str).str.strip().replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})

    # Convert id and year to numeric
    df["id"] = pd.to_numeric(df["id"], errors="coerce")
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df.dropna(subset=["id"]).copy()
    df["id"] = df["id"].astype(int)

    # 3. Remove duplicate product IDs
    duplicate_ids_removed = int(df["id"].duplicated().sum())
    df = df.drop_duplicates(subset=["id"], keep="first").copy()

    # 4. Drop rows missing essential category fields
    before_essential = len(df)
    df = df.dropna(subset=["gender", "masterCategory", "subCategory", "articleType"]).copy()
    missing_essential_removed = before_essential - len(df)

    # 5. Filter to usable fashion categories
    before_category_filter = len(df)
    df = df[df["masterCategory"].isin(ALLOWED_MASTER_CATEGORIES)].copy()
    df = df[~df["subCategory"].isin(EXCLUDED_SUBCATEGORIES)].copy()
    non_fashion_removed = before_category_filter - len(df)

    # 6. Handle missing values in descriptive metadata
    missing_counts_before_fill = {
        "baseColour": int(df["baseColour"].isna().sum()),
        "season": int(df["season"].isna().sum()),
        "usage": int(df["usage"].isna().sum()),
        "productDisplayName": int(df["productDisplayName"].isna().sum()),
        "year": int(df["year"].isna().sum()),
    }

    df["baseColour"] = df["baseColour"].fillna("Unknown")
    df["season"] = df["season"].fillna("Unknown")
    df["usage"] = df["usage"].fillna("Unknown")
    df["productDisplayName"] = df["productDisplayName"].fillna(df["articleType"])
    df["year"] = df["year"].fillna(0).astype(int)

    # 7. Validate image paths and image file readability
    rel_paths = []
    valid_mask = []
    for product_id in df["id"]:
        img_path = IMAGES_DIR / f"{product_id}.jpg"
        valid = is_valid_image(img_path)
        valid_mask.append(valid)
        # Store relative path using forward slashes for cross-platform compatibility
        rel_paths.append(img_path.relative_to(BASE_DIR).as_posix())

    df["image_path"] = rel_paths
    invalid_or_missing_images = int(len(df) - sum(valid_mask))
    df = df[valid_mask].reset_index(drop=True)

    # 8. Save cleaned CSV
    df.to_csv(CLEANED_CSV_PATH, index=False)

    # 9. Build and save data-quality report
    classifier_counts = (
        df[df["articleType"].isin(CLASSIFIER_CATEGORIES)]["articleType"]
        .value_counts()
        .to_dict()
    )

    report = {
        "raw_records_loaded": raw_count,
        "repaired_csv_rows_extra_commas": repaired_rows,
        "duplicate_ids_removed": duplicate_ids_removed,
        "missing_essential_fields_removed": missing_essential_removed,
        "non_fashion_or_excluded_records_removed": non_fashion_removed,
        "missing_values_filled_in_fashion_subset": missing_counts_before_fill,
        "invalid_or_missing_images_removed": invalid_or_missing_images,
        "final_cleaned_records": len(df),
        "unique_article_types_in_catalog": int(df["articleType"].nunique()),
        "classifier_categories_total_records": int(sum(classifier_counts.values())),
        "classifier_category_counts": classifier_counts,
        "output_cleaned_csv": CLEANED_CSV_PATH.relative_to(BASE_DIR).as_posix(),
    }

    with open(QUALITY_REPORT_PATH, mode="w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    return report


if __name__ == "__main__":
    summary = clean_dataset()
    print("=== StyleSync Phase 2: Data Cleaning Summary ===")
    print(json.dumps(summary, indent=2))
