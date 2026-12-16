"""
Phase 7: Product Retrieval Module for StyleSync.

Connects recommendation outputs with cleaned product records, looks up individual
products by ID, and verifies that every returned image path exists on disk.
"""

from pathlib import Path

import pandas as pd

from config.settings import BASE_DIR, CLEANED_CSV_PATH
from src.recommender import HybridRecommender


class ProductRetriever:
    """Retrieves and validates fashion product records and image paths."""

    def __init__(
        self,
        catalog_path: Path = CLEANED_CSV_PATH,
        base_dir: Path = BASE_DIR,
        recommender: HybridRecommender | None = None,
    ) -> None:
        self.base_dir = base_dir
        self.catalog_df = pd.read_csv(catalog_path)
        # Index records by product ID for fast single-item lookup
        self.products_by_id: dict[int, dict] = {
            int(row["id"]): self._row_to_product_dict(row)
            for _, row in self.catalog_df.iterrows()
        }
        self.recommender = recommender or HybridRecommender(catalog_path=catalog_path)

    @staticmethod
    def _row_to_product_dict(row: pd.Series) -> dict:
        """Convert a cleaned catalog DataFrame row into a clean Python dict."""
        return {
            "id": int(row["id"]),
            "productDisplayName": str(row["productDisplayName"]),
            "masterCategory": str(row["masterCategory"]),
            "subCategory": str(row["subCategory"]),
            "articleType": str(row["articleType"]),
            "baseColour": str(row["baseColour"]),
            "gender": str(row["gender"]),
            "usage": str(row["usage"]),
            "season": str(row["season"]),
            "year": int(row["year"]),
            "image_path": str(row["image_path"]),
        }

    def image_exists(self, rel_image_path: str) -> bool:
        """Verify that the relative image path resolves to an existing non-empty file."""
        if not rel_image_path:
            return False
        full_path = self.base_dir / rel_image_path
        return full_path.is_file() and full_path.stat().st_size > 0

    def get_product_by_id(self, product_id: int) -> dict | None:
        """
        Retrieve a single product by ID.
        Returns None if the product does not exist or its image file is missing.
        """
        product = self.products_by_id.get(int(product_id))
        if product is None:
            return None
        if not self.image_exists(product["image_path"]):
            return None
        return dict(product)

    def validate_recommendations(self, recommendations: list[dict], limit: int = 5) -> list[dict]:
        """
        Match recommendation results with catalog records and drop any broken image paths.
        If fewer than `limit` valid items exist, returns only the available valid results.
        """
        validated: list[dict] = []
        for rec in recommendations:
            product = self.get_product_by_id(int(rec["id"]))
            if product is None:
                continue

            # Attach recommendation-specific fields cleanly
            product["compatibility_score"] = float(rec.get("compatibility_score", 0.0))
            product["reason"] = str(rec.get("reason", ""))
            validated.append(product)

            if len(validated) == limit:
                break

        return validated

    def get_recommendations(
        self,
        predicted_category: str,
        dominant_colour: str,
        usage: str | None = None,
        gender: str | None = None,
        season: str | None = None,
        exclude_product_id: int | None = None,
        top_n: int = 5,
    ) -> list[dict]:
        """
        Generate ranked recommendations and validate every returned product and image path.
        """
        # Request a small buffer of candidates in case any image path on disk is broken
        raw_recs = self.recommender.recommend(
            predicted_category=predicted_category,
            dominant_colour=dominant_colour,
            usage=usage,
            gender=gender,
            season=season,
            exclude_product_id=exclude_product_id,
            top_n=top_n * 2,
        )
        return self.validate_recommendations(raw_recs, limit=top_n)


if __name__ == "__main__":
    retriever = ProductRetriever()

    print("=== 1. Single Product Lookup Test ===")
    found = retriever.get_product_by_id(15970)
    missing = retriever.get_product_by_id(99999999)
    print("Product 15970 found:", found is not None, "| Image exists:", retriever.image_exists(found["image_path"]) if found else False)
    print("Product 99999999 found:", missing)

    print("\n=== 2. Top-5 Retrieval Test (Blue Jeans, Men, Casual) ===")
    top5 = retriever.get_recommendations(
        predicted_category="Jeans",
        dominant_colour="Blue",
        usage="Casual",
        gender="Men",
        exclude_product_id=39386,
        top_n=5,
    )
    print(f"Returned {len(top5)} validated items:")
    for i, item in enumerate(top5, start=1):
        exists = retriever.image_exists(item["image_path"])
        print(f"  {i}. ID {item['id']} | {item['productDisplayName']} | score={item['compatibility_score']:.3f} | path={item['image_path']} (exists={exists})")

    print("\n=== 3. Top-10 Retrieval Test (Black Dresses, Women, Casual) ===")
    top10 = retriever.get_recommendations(
        predicted_category="Dresses",
        dominant_colour="Black",
        usage="Casual",
        gender="Women",
        top_n=10,
    )
    print(f"Returned {len(top10)} validated items:")
    for i, item in enumerate(top10, start=1):
        exists = retriever.image_exists(item["image_path"])
        print(f"  {i}. ID {item['id']} | {item['articleType']} | {item['baseColour']} | score={item['compatibility_score']:.3f} | exists={exists}")

    print("\n=== 4. Broken Path & Fewer-Than-5 Handling Test ===")
    synthetic_recs = [
        {"id": 15970, "compatibility_score": 0.95, "reason": "Valid item 1"},
        {"id": 99999999, "compatibility_score": 0.92, "reason": "Nonexistent product ID"},
        {"id": 53759, "compatibility_score": 0.90, "reason": "Valid item 2"},
    ]
    filtered = retriever.validate_recommendations(synthetic_recs, limit=5)
    print(f"Input candidates: {len(synthetic_recs)} -> Valid returned (without inventing extras): {len(filtered)}")
    print("Returned IDs:", [p["id"] for p in filtered])
