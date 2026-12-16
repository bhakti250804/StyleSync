import { AlertTriangle, CheckCircle2, Palette } from "lucide-react";
import "./PredictionCard.css";

export default function PredictionCard({ prediction, previewUrl }) {
  if (!prediction) return null;

  const category = prediction.predicted_category || prediction.category;
  const confidencePct =
    typeof prediction.confidence === "number"
      ? `${(prediction.confidence * 100).toFixed(1)}%`
      : "—";

  return (
    <div className="surface-card prediction-card">
      {previewUrl && (
        <div className="prediction-thumb-wrap">
          <img
            src={previewUrl}
            alt={`Uploaded ${category}`}
            className="prediction-thumb"
          />
        </div>
      )}

      <div>
        <p className="prediction-eyebrow">Identified Garment</p>
        <h3 className="prediction-category">{category}</h3>

        <div className="prediction-badges">
          <span
            className={`prediction-badge ${
              prediction.low_confidence ? "warning" : "success"
            }`}
          >
            {prediction.low_confidence ? (
              <AlertTriangle size={15} />
            ) : (
              <CheckCircle2 size={15} />
            )}
            Confidence: {confidencePct}
          </span>

          {prediction.dominant_colour && (
            <span className="prediction-badge">
              <Palette size={15} />
              Colour: {prediction.dominant_colour}
            </span>
          )}
        </div>

        {prediction.message && (
          <p className="prediction-message">{prediction.message}</p>
        )}
      </div>
    </div>
  );
}
