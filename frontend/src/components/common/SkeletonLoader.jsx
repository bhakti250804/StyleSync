import "./SkeletonLoader.css";

export default function SkeletonLoader({ count = 5 }) {
  return (
    <div className="skeleton-grid" aria-busy="true" aria-label="Loading recommendations">
      {Array.from({ length: count }).map((_, index) => (
        <div key={index} className="skeleton-card">
          <div className="skeleton-image" />
          <div className="skeleton-body">
            <div className="skeleton-line short" />
            <div className="skeleton-line medium" />
            <div className="skeleton-line short" />
          </div>
        </div>
      ))}
    </div>
  );
}
