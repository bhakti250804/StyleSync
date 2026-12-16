"""
Phase 8: FastAPI Backend for StyleSync.

Loads the trained MobileNetV2 model, class names, and ProductRetriever once at startup
and exposes prediction, hybrid recommendation, and product lookup endpoints.
"""

import io
import os
from contextlib import asynccontextmanager
from pathlib import Path

import numpy as np
from fastapi import FastAPI, File, HTTPException, Query, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from PIL import Image, UnidentifiedImageError

from app.schemas import (
    CategoriesResponse,
    HealthResponse,
    PredictionResponse,
    ProductResponse,
    RecommendationResponse,
)
from config.settings import (
    ALLOWED_IMAGE_EXTENSIONS,
    BASE_DIR,
    CONFIDENCE_THRESHOLD,
    IMAGES_DIR,
    MAX_UPLOAD_SIZE_BYTES,
    MODEL_PATH,
)

os.environ.setdefault("KERAS_HOME", str(BASE_DIR / ".keras_cache"))

import tensorflow as tf  # noqa: E402

from src.color_extractor import extract_dominant_colour  # noqa: E402
from src.evaluate import load_class_names  # noqa: E402
from src.preprocessing import preprocess_pil_image  # noqa: E402
from src.product_retriever import ProductRetriever  # noqa: E402


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load ML model, class mappings, and product catalog once on server startup."""
    app.state.model = tf.keras.models.load_model(MODEL_PATH)
    app.state.class_names = load_class_names()
    app.state.retriever = ProductRetriever()
    yield


app = FastAPI(
    title="StyleSync API",
    description="AI-Powered Fashion Mix & Match Recommendation System (MobileNetV2 + Hybrid Rules)",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS for the React frontend (Vite dev & preview origins)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve product images for the React frontend
if IMAGES_DIR.is_dir():
    app.mount("/images", StaticFiles(directory=str(IMAGES_DIR)), name="images")


async def _read_and_validate_image(file: UploadFile) -> Image.Image:
    """Validate uploaded file extension, MIME type, size, and image readability."""
    filename = file.filename or ""
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file extension '{ext}'. Allowed: {sorted(ALLOWED_IMAGE_EXTENSIONS)}",
        )

    if file.content_type and not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid content type '{file.content_type}'. Expected an image file.",
        )

    contents = await file.read()
    if not contents:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    if len(contents) > MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="Uploaded file exceeds the 10 MB size limit.",
        )

    try:
        image = Image.open(io.BytesIO(contents))
        image.load()  # Force decoding to catch truncated or corrupted images
        return image.convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or corrupted image file.",
        ) from exc


def _predict_category_and_colour(image: Image.Image) -> tuple[str, float, str]:
    """Run MobileNetV2 category prediction and independent HSV colour extraction."""
    img_array = preprocess_pil_image(image)
    batch = np.expand_dims(img_array, axis=0)
    probs = app.state.model.predict(batch, verbose=0)[0]

    top_idx = int(np.argmax(probs))
    confidence = round(float(probs[top_idx]), 4)
    category = app.state.class_names[top_idx]
    dominant_colour = extract_dominant_colour(image)
    return category, confidence, dominant_colour


@app.get("/", response_model=HealthResponse, tags=["Health"])
def health_check() -> HealthResponse:
    """Check API status and verify model & catalog are loaded."""
    return HealthResponse(
        status="ok",
        app_name="StyleSync",
        model_loaded=hasattr(app.state, "model") and app.state.model is not None,
        catalog_size=len(app.state.retriever.products_by_id),
    )


@app.get("/categories", response_model=CategoriesResponse, tags=["Catalog"])
def get_categories() -> CategoriesResponse:
    """Return the supported clothing categories predicted by the classifier."""
    categories = app.state.class_names
    return CategoriesResponse(total=len(categories), categories=categories)


@app.post("/predict", response_model=PredictionResponse, tags=["Inference"])
async def predict_clothing(file: UploadFile = File(...)) -> PredictionResponse:
    """Predict clothing category, confidence score, and dominant colour from an uploaded image."""
    image = await _read_and_validate_image(file)
    category, confidence, dominant_colour = _predict_category_and_colour(image)

    low_confidence = confidence < CONFIDENCE_THRESHOLD
    message = (
        f"Low prediction confidence ({confidence:.2f} < {CONFIDENCE_THRESHOLD}). "
        "Please upload a clearer clothing image."
        if low_confidence
        else "Prediction successful."
    )

    return PredictionResponse(
        category=category,
        confidence=confidence,
        dominant_colour=dominant_colour,
        low_confidence=low_confidence,
        message=message,
    )


@app.post("/recommend", response_model=RecommendationResponse, tags=["Recommendations"])
async def recommend_outfit(
    file: UploadFile = File(...),
    usage: str | None = Query(default=None, description="Optional occasion e.g. Casual, Formal, Sports, Ethnic"),
    gender: str | None = Query(default=None, description="Optional target gender e.g. Men, Women, Unisex"),
    top_n: int = Query(default=5, ge=1, le=10, description="Number of recommendations to return (1-10)"),
    exclude_product_id: int | None = Query(default=None, description="Optional dataset product ID to exclude"),
) -> RecommendationResponse:
    """Identify uploaded clothing category/colour and return hybrid mix-and-match recommendations."""
    image = await _read_and_validate_image(file)
    category, confidence, dominant_colour = _predict_category_and_colour(image)

    low_confidence = confidence < CONFIDENCE_THRESHOLD
    if low_confidence:
        return RecommendationResponse(
            predicted_category=category,
            confidence=confidence,
            dominant_colour=dominant_colour,
            low_confidence=True,
            message=(
                f"Prediction confidence ({confidence:.2f}) is below threshold ({CONFIDENCE_THRESHOLD}). "
                "Cannot generate reliable outfit recommendations."
            ),
            total_recommendations=0,
            recommendations=[],
        )

    recs = app.state.retriever.get_recommendations(
        predicted_category=category,
        dominant_colour=dominant_colour,
        usage=usage,
        gender=gender,
        exclude_product_id=exclude_product_id,
        top_n=top_n,
    )

    message = (
        "Recommendations generated successfully."
        if recs
        else f"No matching recommendations found for {category}."
    )

    return RecommendationResponse(
        predicted_category=category,
        confidence=confidence,
        dominant_colour=dominant_colour,
        low_confidence=False,
        message=message,
        total_recommendations=len(recs),
        recommendations=recs,
    )


@app.get("/products/{product_id}", response_model=ProductResponse, tags=["Catalog"])
def get_product(product_id: int) -> ProductResponse:
    """Return metadata and validated image path for a specific product ID."""
    product = app.state.retriever.get_product_by_id(product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product ID {product_id} not found or image unavailable.",
        )
    return ProductResponse(**product)
