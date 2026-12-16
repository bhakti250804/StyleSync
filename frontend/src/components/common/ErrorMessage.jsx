import { AlertCircle } from "lucide-react";
import "./ErrorMessage.css";

export default function ErrorMessage({ title = "Something went wrong", message }) {
  if (!message) return null;

  return (
    <div className="error-banner" role="alert">
      <AlertCircle size={18} className="error-banner-icon" />
      <div>
        {title && <p className="error-banner-title">{title}</p>}
        <p>{message}</p>
      </div>
    </div>
  );
}
