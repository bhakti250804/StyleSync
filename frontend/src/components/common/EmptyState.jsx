import { Sparkles } from "lucide-react";
import "./EmptyState.css";

export default function EmptyState({
  icon: Icon = Sparkles,
  title = "No recommendations yet",
  message = "Upload a clothing image above and click Analyze My Outfit to view matching pieces.",
}) {
  return (
    <div className="empty-state">
      <div className="empty-state-icon">
        <Icon size={22} />
      </div>
      <h3 className="empty-state-title">{title}</h3>
      <p className="empty-state-message">{message}</p>
    </div>
  );
}
