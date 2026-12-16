"""
Phase 6: Dominant Colour Extraction Module for StyleSync.

Kept separate from MobileNetV2 classification so colour detection works
for any user-uploaded image without requiring a dataset lookup.
"""

import colorsys

import numpy as np
from PIL import Image


def _rgb_to_colour_name(rgb: np.ndarray) -> str:
    """
    Convert an RGB triplet (0-255) into a fashion colour label using HSV thresholds.
    Using HSV avoids misclassifying muted denim or dark fabrics due to lighting shifts.
    """
    r, g, b = (float(rgb[0]) / 255.0, float(rgb[1]) / 255.0, float(rgb[2]) / 255.0)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h_deg = h * 360.0

    # Achromatic (low colour saturation): Black, Grey, or White
    if s < 0.14:
        if v < 0.28:
            return "Black"
        if v < 0.80:
            return "Grey"
        return "White"

    # Chromatic colours grouped by Hue angle (0 - 360 degrees)
    if h_deg < 15.0 or h_deg >= 340.0:
        if v < 0.45:
            return "Maroon"
        if s < 0.45 and v > 0.65:
            return "Pink"
        return "Red"

    if h_deg < 45.0:
        if v < 0.50:
            return "Brown"
        if s < 0.35 and v >= 0.72:
            return "Beige"
        return "Orange"

    if h_deg < 70.0:
        if v < 0.55 or s < 0.45:
            return "Olive"
        return "Yellow"

    if h_deg < 160.0:
        return "Green"

    if h_deg < 190.0:
        return "Teal"

    if h_deg < 255.0:
        if v < 0.38:
            return "Navy Blue"
        return "Blue"

    if h_deg >= 305.0 and v > 0.55:
        return "Pink"

    return "Purple"


def extract_dominant_colour(image: Image.Image) -> str:
    """
    Extract the dominant clothing colour from a PIL image.

    Crops the center 50% of the image and ignores near-white studio background
    pixels unless the garment itself is predominantly white.
    """
    rgb_img = image.convert("RGB").resize((80, 80), Image.Resampling.BILINEAR)
    pixels = np.asarray(rgb_img, dtype=np.float32)

    # Center 50% crop keeps focus on the garment rather than outer background
    h, w, _ = pixels.shape
    center_crop = pixels[int(h * 0.25) : int(h * 0.75), int(w * 0.25) : int(w * 0.75)]
    flat_pixels = center_crop.reshape(-1, 3)

    # Ignore near-white studio background pixels (R, G, B all >= 230)
    non_white_mask = np.any(flat_pixels < 230, axis=1)
    foreground_pixels = flat_pixels[non_white_mask]

    # If very few non-white pixels exist in the center, the garment itself is White
    if len(foreground_pixels) < 0.12 * len(flat_pixels):
        return "White"

    median_rgb = np.median(foreground_pixels, axis=0)
    return _rgb_to_colour_name(median_rgb)


if __name__ == "__main__":
    import pandas as pd
    from config.settings import BASE_DIR, CLEANED_CSV_PATH

    sample_df = pd.read_csv(CLEANED_CSV_PATH).head(8)
    print("=== StyleSync Phase 6: Colour Extraction Smoke Test ===")
    for _, row in sample_df.iterrows():
        with Image.open(BASE_DIR / row["image_path"]) as img:
            detected = extract_dominant_colour(img)
        print(
            f"ID {row['id']} | {row['articleType']} | "
            f"Dataset Colour: {row['baseColour']} -> Extracted: {detected}"
        )
