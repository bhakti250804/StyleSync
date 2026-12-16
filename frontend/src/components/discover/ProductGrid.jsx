import EmptyState from "../common/EmptyState.jsx";
import SkeletonLoader from "../common/SkeletonLoader.jsx";
import ProductCard from "./ProductCard.jsx";
import "./ProductGrid.css";

export default function ProductGrid({
  products = [],
  isLoading = false,
  skeletonCount = 5,
  emptyTitle,
  emptyMessage,
}) {
  if (isLoading) {
    return <SkeletonLoader count={skeletonCount} />;
  }

  if (!products.length) {
    return <EmptyState title={emptyTitle} message={emptyMessage} />;
  }

  return (
    <div className="product-grid">
      {products.map((product) => (
        <ProductCard key={product.id} product={product} />
      ))}
    </div>
  );
}
