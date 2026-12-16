import { useRef } from "react";
import { RefreshCw, Trash2 } from "lucide-react";
import Button from "../common/Button.jsx";
import { validateImageFile } from "./ImageUpload.jsx";
import "./ImagePreview.css";

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export default function ImagePreview({
  file,
  previewUrl,
  onReplace,
  onRemove,
  onValidationError,
  disabled = false,
}) {
  const replaceInputRef = useRef(null);

  const handleReplaceChange = (event) => {
    const newFile = event.target.files?.[0];
    event.target.value = "";
    if (!newFile) return;

    const error = validateImageFile(newFile);
    if (error) {
      onValidationError?.(error);
      return;
    }
    onReplace?.(newFile);
  };

  return (
    <div className="preview-card">
      <div className="preview-image-box">
        <img
          src={previewUrl}
          alt={file ? `Selected item: ${file.name}` : "Selected clothing preview"}
          className="preview-image"
        />
      </div>

      <div className="preview-footer">
        <div className="preview-file-info">
          <p className="preview-file-name">{file?.name}</p>
          {file && <p className="preview-file-size">{formatBytes(file.size)}</p>}
        </div>

        <div className="preview-actions">
          <input
            ref={replaceInputRef}
            type="file"
            accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
            style={{ display: "none" }}
            onChange={handleReplaceChange}
            disabled={disabled}
          />
          <Button
            variant="outline"
            size="sm"
            disabled={disabled}
            onClick={() => replaceInputRef.current?.click()}
          >
            <RefreshCw size={15} />
            Replace
          </Button>
          <Button
            variant="outline"
            size="sm"
            disabled={disabled}
            onClick={onRemove}
          >
            <Trash2 size={15} />
            Remove
          </Button>
        </div>
      </div>
    </div>
  );
}
