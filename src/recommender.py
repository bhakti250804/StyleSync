"""
Phase 6: Hybrid Recommendation Engine for StyleSync.

Combines:
  A. Rule-Based Filtering (from config/compatibility_rules.json)
  B. Content-Based Metadata Scoring (category, colour, usage, gender/season)

Note: This engine uses predefined fashion compatibility rules and metadata scoring,
not a trained deep-learning outfit-compatibility model.
"""

import json
from pathlib import Path

import pandas as pd

from config.settings import CLEANED_CSV_PATH, COMPATIBILITY_RULES_PATH


class HybridRecommender:
    """Rule-based + content-based fashion mix-and-match recommender."""

    def __init__(
        self,
        catalog_path: Path = CLEANED_CSV_PATH,
        rules_path: Path = COMPATIBILITY_RULES_PATH,
    ) -> None:
        self.catalog_df = pd.read_csv(catalog_path)
        with open(rules_path, mode="r", encoding="utf-8") as f:
            self.rules = json.load(f)

        self.weights = self.rules["weights"]
        self.category_rules = self.rules["category_rules"]
        self.colour_rules = self.rules["colour_rules"]
        self.neutral_colours = set(self.rules.get("neutral_colours", []))
        self.default_usage = self.rules.get("default_usage_by_category", {})

    def _category_score(self, candidate_type: str, compatible_list: list[str]) -> float:
        """Higher score for top-priority compatible categories in the rule list."""
        rank = compatible_list.index(candidate_type)
        # Scale smoothly from 1.0 (first item) down to 0.65 (last item)
        if len(compatible_list) <= 1:
            return 1.0
        return 1.0 - 0.35 * (rank / (len(compatible_list) - 1))

    def _colour_score(self, candidate_colour: str, compatible_colours: list[str]) -> float:
        """Score colour harmony using colour_rules with neutral fallback."""
        if candidate_colour in compatible_colours:
            return 1.0
        if candidate_colour in self.neutral_colours:
            return 0.65
        return 0.20

    def _usage_score(self, candidate_usage: str, target_usage: str) -> float:
        """Score occasion compatibility."""
        if candidate_usage == target_usage:
            return 1.0
        if candidate_usage in ("Casual", "Unknown"):
            return 0.50
        return 0.20

    def _other_score(
        self,
        candidate_gender: str,
        candidate_season: str,
        target_gender: str | None,
        target_season: str | None,
    ) -> float:
        """Score optional gender and season compatibility."""
        score = 0.0
        if target_gender:
            if candidate_gender == target_gender or candidate_gender == "Unisex":
                score += 0.70
            elif target_gender == "Unisex":
                score += 0.50
        else:
            score += 0.35

        if target_season:
            if candidate_season == target_season:
                score += 0.30
        else:
            score += 0.15
        return min(score, 1.0)

    def _build_explanation(
        self,
        input_category: str,
        input_colour: str,
        target_usage: str,
        row: pd.Series,
        cat_s: float,
        col_s: float,
        use_s: float,
    ) -> str:
        """Generate a short, beginner-friendly explanation for why this item was recommended."""
        reasons = [f"{row['articleType']} pairs well with {input_category}"]
        if col_s >= 1.0:
            reasons.append(f"{row['baseColour']} matches {input_colour}")
        elif col_s >= 0.65:
            reasons.append(f"{row['baseColour']} is a versatile neutral")

        if use_s >= 1.0:
            reasons.append(f"matches {target_usage} occasion")
        return "; ".join(reasons)

    def recommend(
        self,
        predicted_category: str,
        dominant_colour: str,
        usage: str | None = None,
        gender: str | None = None,
        season: str | None = None,
        exclude_product_id: int | None = None,
        top_n: int = 5,
        max_per_category: int = 2,
    ) -> list[dict]:
        """
        Return top-N complementary product recommendations with scores and explanations.
        """
        compatible_categories = self.category_rules.get(predicted_category, [])
        if not compatible_categories:
            return []

        target_usage = usage or self.default_usage.get(predicted_category, "Casual")
        compatible_colours = self.colour_rules.get(
            dominant_colour, self.colour_rules.get("Default", [])
        )

        # Rule-based filtering
        candidates = self.catalog_df[
            self.catalog_df["articleType"].isin(compatible_categories)
        ].copy()

        # Never recommend the uploaded product as its own match
        if exclude_product_id is not None:
            candidates = candidates[candidates["id"] != int(exclude_product_id)]

        if candidates.empty:
            return []

        # Content-based weighted scoring
        w_cat = float(self.weights["category"])
        w_col = float(self.weights["colour"])
        w_use = float(self.weights["usage"])
        w_oth = float(self.weights["other"])

        scored_records = []
        for _, row in candidates.iterrows():
            cat_s = self._category_score(row["articleType"], compatible_categories)
            col_s = self._colour_score(row["baseColour"], compatible_colours)
            use_s = self._usage_score(row["usage"], target_usage)
            oth_s = self._other_score(row["gender"], row["season"], gender, season)

            total_score = round(
                w_cat * cat_s + w_col * col_s + w_use * use_s + w_oth * oth_s,
                4,
            )

            scored_records.append(
                {
                    "id": int(row["id"]),
                    "productDisplayName": row["productDisplayName"],
                    "articleType": row["articleType"],
                    "masterCategory": row["masterCategory"],
                    "subCategory": row["subCategory"],
                    "baseColour": row["baseColour"],
                    "gender": row["gender"],
                    "usage": row["usage"],
                    "season": row["season"],
                    "image_path": row["image_path"],
                    "compatibility_score": total_score,
                    "reason": self._build_explanation(
                        predicted_category,
                        dominant_colour,
                        target_usage,
                        row,
                        cat_s,
                        col_s,
                        use_s,
                    ),
                }
            )

        # Rank highest compatibility score first
        scored_records.sort(key=lambda item: (-item["compatibility_score"], item["id"]))

        # Select top_n while keeping category diversity (at most max_per_category per articleType)
        selected = []
        category_counts: dict[str, int] = {}
        overflow = []

        for item in scored_records:
            cat = item["articleType"]
            if category_counts.get(cat, 0) < max_per_category:
                selected.append(item)
                category_counts[cat] = category_counts.get(cat, 0) + 1
                if len(selected) == top_n:
                    break
            else:
                overflow.append(item)

        # If diversity cap left fewer than top_n items, top up from remaining ranked candidates
        if len(selected) < top_n:
            selected.extend(overflow[: top_n - len(selected)])

        return selected


if __name__ == "__main__":
    recommender = HybridRecommender()
    test_cases = [
        {"predicted_category": "Jeans", "dominant_colour": "Blue", "usage": "Casual", "gender": "Men", "exclude_product_id": 39386},
        {"predicted_category": "Shirts", "dominant_colour": "White", "usage": "Formal", "gender": "Men"},
        {"predicted_category": "Dresses", "dominant_colour": "Black", "usage": "Casual", "gender": "Women"},
        {"predicted_category": "Casual Shoes", "dominant_colour": "Black", "usage": "Casual", "gender": "Men"},
    ]

    for case in test_cases:
        print(f"\n=== Recommendations for {case} ===")
        recs = recommender.recommend(**case, top_n=5)
        for idx, rec in enumerate(recs, start=1):
            print(
                f"{idx}. [{rec['compatibility_score']:.3f}] {rec['productDisplayName']} "
                f"({rec['articleType']}, {rec['baseColour']}, {rec['usage']}) -> {rec['reason']}"
            )
