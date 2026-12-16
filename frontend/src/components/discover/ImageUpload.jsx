import { useRef, useState } from "react";
import { UploadCloud } from "lucide-react";
import Button from "../common/Button.jsx";
import "./ImageUpload.css";

const ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png", ".webp"];
const MAX_SIZE_BYTES = 10 * 1024 * 1024; // 10 MB (matches FastAPI backend)

export function validateImageFile(file) {
  if (!file) {
    return "Please select an image file.";
  }

  const lowerName = file.name.toLowerCase();
  const hasValidExt = ALLOWED_EXTENSIONS.some((ext) => lowerName.endsWith(ext));
  if (!hasValidExt) {
    return "Unsupported file format. Please upload a JPG, JPEG, PNG, or WEBP image.";
  }

  if (file.type && !file.type.startsWith("image/")) {
    return "Invalid file type. Please choose a valid image file.";
  }

  if (file.size === 0) {
    return "The selected file is empty.";
  }

  if (file.size > MAX_SIZE_BYTES) {
    return "File is too large. Please upload an image under 10 MB.";
  }

  return null;
}

export default function ImageUpload({ onFileSelect, onValidationError, disabled = false }) {
  const inputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);

  const handleSelectedFile = (file) => {
    if (!file || disabled) return;
    const error = validateImageFile(file);
    if (error) {
      onValidationError?.(error);
      return;
    }
    onFileSelect?.(file);
  };

  const handleDrop = (event) => {
    event.preventDefault();
    setIsDragging(false);
    const droppedFile = event.dataTransfer.files?.[0];
    handleSelectedFile(droppedFile);
  };

  const handleDragOver = (event) => {
    event.preventDefault();
    if (!disabled) setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const openFilePicker = () => {
    if (!disabled) {
      inputRef.current?.click();
    }
  };

  return (
    <div
      className={`upload-zone ${isDragging ? "is-dragging" : ""}`}
      onDrop={handleDrop}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onClick={openFilePicker}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          openFilePicker();
        }
      }}
      aria-label="Upload clothing image"
    >
      <input
        ref={inputRef}
        type="file"
        accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
        className="upload-input-hidden"
        onChange={(e) => {
          handleSelectedFile(e.target.files?.[0]);
          e.target.value = "";
        }}
        disabled={disabled}
      />

      <div className="upload-icon-wrap">
        <UploadCloud size={26} strokeWidth={1.75} />
      </div>
      <h3 className="upload-title">Drop your clothing photo here</h3>
      <p className="upload-instructions">
        Choose a clear, well-lit image of a single clothing item such as jeans,
        a shirt, dress, shoes, or handbag.
      </p>

      <Button
        variant="secondary"
        size="md"
        disabled={disabled}
        onClick={(e) => {
          e.stopPropagation();
          openFilePicker();
        }}
      >
        Upload Image
      </Button>

      <p className="upload-meta">Supports JPG, JPEG, PNG, WEBP · Max 10 MB</p>
    </div>
  );
}
