import { useEffect, useState } from "react";
import { Sparkles } from "lucide-react";
import Button from "../components/common/Button.jsx";
import ErrorMessage from "../components/common/ErrorMessage.jsx";
import LoadingSpinner from "../components/common/LoadingSpinner.jsx";
import ImagePreview from "../components/discover/ImagePreview.jsx";
import ImageUpload from "../components/discover/ImageUpload.jsx";
import PredictionCard from "../components/discover/PredictionCard.jsx";
import ProductGrid from "../components/discover/ProductGrid.jsx";
import { extractApiErrorMessage, recommendOutfit } from "../services/api.js";
import "./DiscoverPage.css";

export default function DiscoverPage() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [usage, setUsage] = useState("");
  const [gender, setGender] = useState("");
  const [topN, setTopN] = useState(5);

  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  // Create and clean up browser object URL whenever selectedFile changes
  useEffect(() => {
    if (!selectedFile) {
      setPreviewUrl("");
      return undefined;
    }
    const objectUrl = URL.createObjectURL(selectedFile);
    setPreviewUrl(objectUrl);
    return () => URL.revokeObjectURL(objectUrl);
  }, [selectedFile]);

  const handleFileSelect = (file) => {
    setError("");
    setResult(null);
    setSelectedFile(file);
  };

  const handleRemoveFile = () => {
    setSelectedFile(null);
    setResult(null);
    setError("");
  };

  const handleAnalyze = async () => {
    if (!selectedFile || isLoading) return;

    setIsLoading(true);
    setError("");

    try {
      const data = await recommendOutfit(selectedFile, {
        usage,
        gender,
        topN,
      });
      setResult(data);
    } catch (err) {
      setResult(null);
      setError(
        err?.response
          ? extractApiErrorMessage(err)
          : err?.code === "ERR_NETWORK"
          ? extractApiErrorMessage(err)
          : err?.message || extractApiErrorMessage(err)
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <section className="section">
      <div className="container">
        <div className="discover-header">
          <span className="section-eyebrow">Outfit Studio</span>
          <h1 className="section-title">Discover Complementary Pieces</h1>
          <p className="section-subtitle">
            Upload a clothing image to identify its category and dominant colour,
            then explore curated mix-and-match recommendations.
          </p>
        </div>

        <div className="discover-studio">
          <div>
            {!selectedFile ? (
              <ImageUpload
                onFileSelect={handleFileSelect}
                onValidationError={setError}
                disabled={isLoading}
              />
            ) : (
              <ImagePreview
                file={selectedFile}
                previewUrl={previewUrl}
                onReplace={handleFileSelect}
                onRemove={handleRemoveFile}
                onValidationError={setError}
                disabled={isLoading}
              />
            )}
          </div>

          <aside className="discover-controls">
            <h2 className="discover-controls-title">Styling Preferences</h2>
            <p className="discover-controls-sub">
              Optional filters to tailor your outfit pairings.
            </p>

            <div className="form-field">
              <label htmlFor="usage-select" className="form-label">
                Occasion
              </label>
              <select
                id="usage-select"
                className="form-select"
                value={usage}
                onChange={(e) => setUsage(e.target.value)}
                disabled={isLoading}
              >
                <option value="">Any occasion (Auto)</option>
                <option value="Casual">Casual</option>
                <option value="Formal">Formal</option>
                <option value="Sports">Sports</option>
                <option value="Ethnic">Ethnic</option>
              </select>
            </div>

            <div className="form-field">
              <label htmlFor="gender-select" className="form-label">
                Style / Gender
              </label>
              <select
                id="gender-select"
                className="form-select"
                value={gender}
                onChange={(e) => setGender(e.target.value)}
                disabled={isLoading}
              >
                <option value="">All styles</option>
                <option value="Men">Men</option>
                <option value="Women">Women</option>
                <option value="Unisex">Unisex</option>
              </select>
            </div>

            <div className="form-field">
              <label htmlFor="topn-select" className="form-label">
                Number of Recommendations
              </label>
              <select
                id="topn-select"
                className="form-select"
                value={topN}
                onChange={(e) => setTopN(Number(e.target.value))}
                disabled={isLoading}
              >
                <option value={5}>Top 5 Matches</option>
                <option value={8}>Top 8 Matches</option>
                <option value={10}>Top 10 Matches</option>
              </select>
            </div>

            <Button
              variant="primary"
              size="lg"
              fullWidth
              disabled={!selectedFile || isLoading}
              onClick={handleAnalyze}
            >
              <Sparkles size={18} />
              {isLoading ? "Analyzing..." : "Analyze My Outfit"}
            </Button>

            {isLoading && <LoadingSpinner label="Classifying garment & scoring matches..." />}
          </aside>
        </div>

        <div className="discover-results">
          <ErrorMessage message={error} />

          {result && <PredictionCard prediction={result} previewUrl={previewUrl} />}

          {(isLoading || result) && (
            <div className="results-heading-row">
              <h2 className="results-heading">Recommended Pairings</h2>
              {result && !isLoading && (
                <span className="results-count">
                  {result.total_recommendations} item
                  {result.total_recommendations === 1 ? "" : "s"} found
                </span>
              )}
            </div>
          )}

          <ProductGrid
            products={result?.recommendations || []}
            isLoading={isLoading}
            skeletonCount={topN}
            emptyTitle={
              result?.low_confidence
                ? "Low prediction confidence"
                : result
                ? "No matching pieces found"
                : "No outfit analyzed yet"
            }
            emptyMessage={
              result?.low_confidence
                ? result.message
                : result
                ? "Try uploading a clearer image or adjusting the optional filters."
                : "Upload a clothing photo above and click Analyze My Outfit to see personalized pairings."
            }
          />
        </div>
      </div>
    </section>
  );
}
