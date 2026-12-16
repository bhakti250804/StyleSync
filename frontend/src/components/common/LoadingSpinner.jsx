import { Loader2 } from "lucide-react";
import "./LoadingSpinner.css";

export default function LoadingSpinner({ label = "Analyzing your outfit...", size = 20 }) {
  return (
    <div className="spinner-wrap" role="status" aria-live="polite">
      <Loader2 size={size} className="spinner-icon" />
      <span>{label}</span>
    </div>
  );
}
