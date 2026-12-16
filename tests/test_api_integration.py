"""
Phase 9: End-to-End Integration Tests for StyleSync FastAPI Backend.

Tests the complete upload -> classification -> colour extraction -> hybrid recommendation
-> product retrieval workflow, including edge cases and invalid inputs.
"""

import io
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image

from app.main import app
from config.settings import BASE_DIR, MAX_UPLOAD_SIZE_BYTES


class StyleSyncIntegrationTests(unittest.TestCase):
    """Integration test suite using FastAPI TestClient with a single startup load."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._client_cm = TestClient(app)
        cls.client = cls._client_cm.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls._client_cm.__exit__(None, None, None)

    def test_health_categories_and_docs(self) -> None:
        r_health = self.client.get("/")
        self.assertEqual(r_health.status_code, 200)
        data = r_health.json()
        self.assertEqual(data["status"], "ok")
        self.assertTrue(data["model_loaded"])
        self.assertEqual(data["catalog_size"], 38889)

        r_cats = self.client.get("/categories")
        self.assertEqual(r_cats.status_code, 200)
        self.assertEqual(r_cats.json()["total"], 14)

        r_docs = self.client.get("/docs")
        self.assertEqual(r_docs.status_code, 200)

    def test_predict_across_unseen_test_categories(self) -> None:
        samples = [
            ("images/16518.jpg", "Jeans"),
            ("images/9592.jpg", "Shirts"),
            ("images/54974.jpg", "Dresses"),
            ("images/25659.jpg", "Watches"),
            ("images/6763.jpg", "Tshirts"),
        ]
        for rel_path, expected_category in samples:
            with self.subTest(image=rel_path):
                with open(BASE_DIR / rel_path, "rb") as f:
                    resp = self.client.post("/predict", files={"file": (rel_path, f, "image/jpeg")})
                self.assertEqual(resp.status_code, 200)
                body = resp.json()
                self.assertEqual(body["category"], expected_category)
                self.assertGreaterEqual(body["confidence"], 0.45)
                self.assertTrue(bool(body["dominant_colour"]))
                self.assertFalse(body["low_confidence"])

    def test_end_to_end_recommendation_workflow(self) -> None:
        cases = [
            {"id": 16518, "path": "images/16518.jpg", "usage": "Casual", "gender": "Men", "top_n": 5},
            {"id": 9592, "path": "images/9592.jpg", "usage": "Formal", "gender": "Men", "top_n": 5},
            {"id": 54974, "path": "images/54974.jpg", "usage": "Casual", "gender": "Women", "top_n": 8},
            {"id": 51756, "path": "images/51756.jpg", "usage": "Casual", "gender": "Women", "top_n": 5},
        ]
        for case in cases:
            with self.subTest(product_id=case["id"]):
                with open(BASE_DIR / case["path"], "rb") as f:
                    resp = self.client.post(
                        "/recommend",
                        params={
                            "usage": case["usage"],
                            "gender": case["gender"],
                            "top_n": case["top_n"],
                            "exclude_product_id": case["id"],
                        },
                        files={"file": (case["path"], f, "image/jpeg")},
                    )
                self.assertEqual(resp.status_code, 200)
                body = resp.json()
                self.assertFalse(body["low_confidence"])
                self.assertEqual(body["total_recommendations"], len(body["recommendations"]))
                self.assertGreater(body["total_recommendations"], 0)
                self.assertLessEqual(body["total_recommendations"], case["top_n"])

                returned_ids = [rec["id"] for rec in body["recommendations"]]
                self.assertNotIn(case["id"], returned_ids)

                for rec in body["recommendations"]:
                    self.assertGreater(rec["compatibility_score"], 0.0)
                    self.assertLessEqual(rec["compatibility_score"], 1.0)
                    self.assertTrue(bool(rec["reason"]))
                    # Verify product lookup endpoint & static image endpoint both work
                    prod_resp = self.client.get(f"/products/{rec['id']}")
                    self.assertEqual(prod_resp.status_code, 200)
                    img_resp = self.client.get(f"/{rec['image_path']}")
                    self.assertEqual(img_resp.status_code, 200)

    def test_non_dataset_png_upload(self) -> None:
        # Simulate a user-uploaded PNG image not present in styles.csv
        img = Image.new("RGB", (224, 224), color=(30, 80, 170))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)

        pred_resp = self.client.post("/predict", files={"file": ("custom_blue.png", buf, "image/png")})
        self.assertEqual(pred_resp.status_code, 200)
        self.assertEqual(pred_resp.json()["dominant_colour"], "Blue")

    def test_low_confidence_prediction_handling(self) -> None:
        # Force threshold > 1.0 to verify low-confidence handling end-to-end
        with open(BASE_DIR / "images/16518.jpg", "rb") as f:
            with patch("app.main.CONFIDENCE_THRESHOLD", 1.01):
                pred_resp = self.client.post("/predict", files={"file": ("16518.jpg", f, "image/jpeg")})
                self.assertEqual(pred_resp.status_code, 200)
                self.assertTrue(pred_resp.json()["low_confidence"])

                f.seek(0)
                rec_resp = self.client.post("/recommend", files={"file": ("16518.jpg", f, "image/jpeg")})
                self.assertEqual(rec_resp.status_code, 200)
                rec_body = rec_resp.json()
                self.assertTrue(rec_body["low_confidence"])
                self.assertEqual(rec_body["total_recommendations"], 0)
                self.assertEqual(rec_body["recommendations"], [])

    def test_invalid_inputs_and_error_codes(self) -> None:
        # 1. Missing upload file
        self.assertEqual(self.client.post("/predict").status_code, 422)

        # 2. Unsupported file extension
        r_ext = self.client.post("/predict", files={"file": ("notes.txt", b"hello", "text/plain")})
        self.assertEqual(r_ext.status_code, 400)

        # 3. Empty file
        r_empty = self.client.post("/predict", files={"file": ("empty.jpg", b"", "image/jpeg")})
        self.assertEqual(r_empty.status_code, 400)

        # 4. Corrupted image bytes
        r_corrupt = self.client.post("/predict", files={"file": ("corrupt.jpg", b"not-an-image", "image/jpeg")})
        self.assertEqual(r_corrupt.status_code, 400)

        # 5. Oversized payload (> 10 MB)
        oversized = b"x" * (MAX_UPLOAD_SIZE_BYTES + 1)
        r_large = self.client.post("/predict", files={"file": ("huge.jpg", oversized, "image/jpeg")})
        self.assertEqual(r_large.status_code, 413)

        # 6. Invalid top_n query parameter
        with open(BASE_DIR / "images/16518.jpg", "rb") as f:
            r_topn = self.client.post(
                "/recommend",
                params={"top_n": 25},
                files={"file": ("16518.jpg", f, "image/jpeg")},
            )
        self.assertEqual(r_topn.status_code, 422)

        # 7. Missing product ID
        self.assertEqual(self.client.get("/products/99999999").status_code, 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
