"""
Pydantic response schemas for the StyleSync FastAPI backend.
"""

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    app_name: str
    model_loaded: bool
    catalog_size: int


class CategoriesResponse(BaseModel):
    total: int
    categories: list[str]


class PredictionResponse(BaseModel):
    category: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    dominant_colour: str
    low_confidence: bool
    message: str


class ProductResponse(BaseModel):
    id: int
    productDisplayName: str
    masterCategory: str
    subCategory: str
    articleType: str
    baseColour: str
    gender: str
    usage: str
    season: str
    year: int
    image_path: str


class RecommendedProductResponse(ProductResponse):
    compatibility_score: float
    reason: str


class RecommendationResponse(BaseModel):
    predicted_category: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    dominant_colour: str
    low_confidence: bool
    message: str
    total_recommendations: int
    recommendations: list[RecommendedProductResponse]
