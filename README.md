# StyleSync – AI-Powered Fashion Mix & Match Recommendation System

StyleSync is an end-to-end computer vision and fashion recommendation backend built with **TensorFlow (MobileNetV2 Transfer Learning)**, **Pillow/NumPy**, and **FastAPI**. Given an uploaded image of a clothing item, StyleSync classifies the category, extracts its dominant colour, and recommends complementary fashion items from a cleaned product catalog.

---

## System Architecture & Workflow

```text
User Image Upload (JPG / PNG / WEBP)
        │
        ▼
FastAPI Validation (_read_and_validate_image)
        │
        ├──► MobileNetV2 Classifier (224×224 RGB) ──► Predicted Category + Confidence
        │
        └──► HSV Colour Extractor (center 50% crop) ─► Dominant Colour
                                                               │
                                                               ▼
                                          Hybrid Recommendation Engine
                                    (compatibility_rules.json + weighted scoring)
                                                               │
                                                               ▼
                                             Product Retriever & Validator
                                    (styles_cleaned.csv + disk image verification)
                                                               │
                                                               ▼
                                      JSON Response + /images/<id>.jpg URLs
```

### Important Distinction: Trained AI vs. Rule-Based Logic
- **Trained Deep Learning Component:** Only the **clothing category classifier** (`MobileNetV2` pretrained on ImageNet with a custom `GlobalAveragePooling2D → Dense(128, ReLU) → Dropout(0.3) → Dense(14, Softmax)` head) is a trained neural network.
- **Image Processing Component:** Dominant colour extraction (`src/color_extractor.py`) uses deterministic RGB-to-HSV colour mapping on foreground pixels.
- **Recommendation Component:** Outfit mix-and-match ranking (`src/recommender.py`) is a **hybrid rule-based + content-based metadata scorer** (not a trained deep learning compatibility model), combining:
  - Category compatibility (`40%`) from `config/compatibility_rules.json`
  - Colour harmony (`30%`) from `config/compatibility_rules.json`
  - Usage/occasion match (`20%`)
  - Gender & season compatibility (`10%`)

---

## Project Structure

```text
StyleSync/
├── app/
│   ├── __init__.py
│   ├── main.py                     # FastAPI application, lifespan loader, and endpoints
│   └── schemas.py                  # Pydantic response models
├── config/
│   ├── __init__.py
│   ├── settings.py                 # Configurable relative paths, hyperparameters, thresholds
│   └── compatibility_rules.json    # Externalized category, colour, and weight rules
├── data/
│   └── processed/
│       ├── styles_cleaned.csv      # Cleaned catalog (38,889 valid fashion items)
│       ├── data_quality_report.json
│       └── splits/                 # Stratified 70% / 15% / 15% train, val, test CSVs
├── images/                         # Original dataset product images (<id>.jpg)
├── models/
│   ├── class_indices.json          # Category-to-index mapping (14 classes)
│   └── stylesync_mobilenetv2.keras # Best saved MobileNetV2 transfer learning model
├── reports/
│   ├── training_history.json       # Epoch-by-epoch train/val metrics
│   ├── training_history.png        # Accuracy & loss plot
│   ├── evaluation_report.json      # Per-class precision, recall, F1, test accuracy
│   └── confusion_matrix.png        # 14×14 test set confusion matrix
├── src/
│   ├── __init__.py
│   ├── data_cleaning.py            # Phase 2: CSV repair, filtering, image validation
│   ├── preprocessing.py            # Phase 3: Stratified splits & 224×224 MobileNetV2 pipeline
│   ├── model.py                    # Phase 4: MobileNetV2 build & training script
│   ├── evaluate.py                 # Phase 5: Test-set evaluation & confusion matrix
│   ├── color_extractor.py          # Phase 6: Independent HSV dominant-colour extractor
│   ├── recommender.py              # Phase 6: Hybrid rule + metadata scorer
│   └── product_retriever.py        # Phase 7: Catalog lookup & image path verification
├── tests/
│   ├── __init__.py
│   └── test_api_integration.py     # Phase 9: End-to-end FastAPI integration tests
├── requirements.txt
└── styles.csv                      # Original raw dataset CSV (unmodified)
```

---

## Model Performance Summary

- **Catalog cleaned:** `38,889` fashion products across `85` `articleType`s (`Apparel`, `Footwear`, `Accessories`).
- **Classifier dataset:** `26,799` images across `14` core classes (`18,759` train / `4,020` val / `4,020` test).
- **Test Accuracy (`4,020` unseen images):** **`88.71%`** (`macro F1: 0.8511`, `weighted F1: 0.8900`).
- **Strongest classes:** `Watches` (F1 `0.9987`), `Handbags` (F1 `0.9808`), `Heels` (F1 `0.9474`), `Tshirts` (F1 `0.9292`), `Shorts` (F1 `0.9250`), `Shirts` (F1 `0.9077`).
- **Challenging classes:** `Dresses` (F1 `0.6009`), `Jackets` (F1 `0.6542`), `Tops` (F1 `0.6839`) due to visual similarity at `60 × 80` thumbnail resolution and minority-class weighting.

---

## Setup & Execution Commands

Run all commands from inside the `StyleSync/` directory:

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Pipeline Modules (Optional — Pre-generated Artifacts Included)
```bash
# Phase 2: Clean styles.csv & validate image files
python -m src.data_cleaning

# Phase 3: Create stratified splits & class_indices.json
python -m src.preprocessing

# Phase 4: Train MobileNetV2 classifier
python -m src.model

# Phase 5: Evaluate on test set & generate confusion matrix
python -m src.evaluate

# Phase 6 & 7: Smoke-test colour extractor, recommender, and retriever
python -m src.color_extractor
python -m src.recommender
python -m src.product_retriever
```

### 3. Run FastAPI Backend Server
```bash
uvicorn app.main:app --reload
```
Once running, open Swagger UI at:
- **Swagger Docs:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`

### 4. Run Integration Tests
```bash
python -m unittest discover -s tests -v
```

---

## API Endpoints & Sample Responses

### 1. `GET /` — Health Check
```json
{
  "status": "ok",
  "app_name": "StyleSync",
  "model_loaded": true,
  "catalog_size": 38889
}
```

### 2. `GET /categories` — Supported Classifier Categories
```json
{
  "total": 14,
  "categories": [
    "Casual Shoes", "Dresses", "Handbags", "Heels", "Jackets",
    "Jeans", "Kurtas", "Shirts", "Shorts", "Sports Shoes",
    "Tops", "Trousers", "Tshirts", "Watches"
  ]
}
```

### 3. `POST /predict` — Predict Category & Dominant Colour
- **Form Data:** `file` (`.jpg`, `.jpeg`, `.png`, or `.webp`, max `10 MB`)
```json
{
  "category": "Jeans",
  "confidence": 0.9966,
  "dominant_colour": "Blue",
  "low_confidence": false,
  "message": "Prediction successful."
}
```

### 4. `POST /recommend` — Predict & Recommend Complementary Products
- **Form Data:** `file` (image upload)
- **Optional Query Parameters:** `usage` (`Casual`, `Formal`, `Sports`, `Ethnic`), `gender` (`Men`, `Women`, `Unisex`), `top_n` (`1–10`, default `5`), `exclude_product_id` (int)
```json
{
  "predicted_category": "Jeans",
  "confidence": 0.9966,
  "dominant_colour": "Blue",
  "low_confidence": false,
  "message": "Recommendations generated successfully.",
  "total_recommendations": 5,
  "recommendations": [
    {
      "id": 2050,
      "productDisplayName": "Lee Men Essential Black Shirt",
      "masterCategory": "Apparel",
      "subCategory": "Topwear",
      "articleType": "Shirts",
      "baseColour": "Black",
      "gender": "Men",
      "usage": "Casual",
      "season": "Summer",
      "year": 2011,
      "image_path": "images/2050.jpg",
      "compatibility_score": 0.985,
      "reason": "Shirts pairs well with Jeans; Black matches Blue; matches Casual occasion"
    }
  ]
}
```
- If prediction confidence is below `0.45` (`CONFIDENCE_THRESHOLD`), `low_confidence` is `true` and `recommendations` returns `[]` safely.

### 5. `GET /products/{product_id}` — Lookup Single Product
```json
{
  "id": 15970,
  "productDisplayName": "Turtle Check Men Navy Blue Shirt",
  "masterCategory": "Apparel",
  "subCategory": "Topwear",
  "articleType": "Shirts",
  "baseColour": "Navy Blue",
  "gender": "Men",
  "usage": "Casual",
  "season": "Fall",
  "year": 2011,
  "image_path": "images/15970.jpg"
}
```
- Returns `404 Not Found` if the product ID does not exist or its image is unavailable.

### 6. `GET /images/{filename}` — Serve Product Image
- Returns the static JPEG product image directly (e.g., `GET /images/2050.jpg`), ready for frontend `<img>` tags.

---

## Frontend Integration Readiness

The backend is structured for drop-in frontend integration (React, Next.js, Streamlit, or plain HTML/JS):
1. **Static Image URLs:** Every product's `image_path` (e.g., `images/2050.jpg`) maps directly to `http://<host>:8000/images/2050.jpg`.
2. **Typed JSON Contracts:** All responses follow strict Pydantic models in `app/schemas.py`.
3. **Enabling CORS:** When connecting a browser frontend running on another port (such as `http://localhost:3000` or `http://localhost:5173`), add `CORSMiddleware` in `app/main.py`:
   ```python
   from fastapi.middleware.cors import CORSMiddleware

   app.add_middleware(
       CORSMiddleware,
       allow_origins=["http://localhost:3000", "http://localhost:5173"],
       allow_credentials=True,
       allow_methods=["*"],
       allow_headers=["*"],
   )
   ```
