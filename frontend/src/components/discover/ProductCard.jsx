import { useState } from "react";
import { getImageUrl } from "../../services/api.js";
import "./ProductCard.css";

export default function ProductCard({ product }) {
  const [imageError, setImageError] = useState(false);

  const imageUrl = getImageUrl(product.image_path);
  const matchPercent =
    typeof product.compatibility_score === "number"
      ? `${Math.round(product.compatibility_score * 100)}% Match`
      : null;

  return (
    <article className="product-card">
      <div className="product-image-wrap">
        {!imageError && imageUrl ? (
          <img
            src={imageUrl}
            alt={product.productDisplayName || product.articleType}
            className="product-image"
            loading="lazy"
            onError={() => setImageError(true)}
          />
        ) : (
          <span className="product-image-fallback">Image unavailable</span>
        )}

        {matchPercent && (
          <span className="product-score-badge">{matchPercent}</span>
        )}
      </div>

      <div className="product-body">
        <span className="product-category">
          {product.articleType || product.subCategory}
        </span>

        <h4 className="product-title">
          {product.productDisplayName || product.articleType}
        </h4>

        <div className="product-meta">
          {product.baseColour && (
            <span className="product-tag">{product.baseColour}</span>
          )}
          {product.usage && product.usage !== "Unknown" && (
            <span className="product-tag">{product.usage}</span>
          )}
          {product.gender && (
            <span className="product-tag">{product.gender}</span>
          )}
        </div>

        {product.reason && (
          <p className="product-reason">{product.reason}</p>
        )}
      </div>
    </article>
  );
}
