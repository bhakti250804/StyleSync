import axios from "axios";

export const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000"
).replace(/\/+$/, "");

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000,
});

/**
 * Convert Axios / FastAPI error responses into readable user-facing messages.
 */
export function extractApiErrorMessage(error) {
  if (!error) return "An unexpected error occurred.";

  if (error.code === "ECONNABORTED") {
    return "Request timed out. Please try again in a moment.";
  }

  if (error.code === "ERR_NETWORK" || !error.response) {
    return `Unable to reach the StyleSync server at ${API_BASE_URL}. Please ensure the FastAPI backend is running.`;
  }

  const { status, data } = error.response;

  if (typeof data?.detail === "string") {
    return data.detail;
  }

  if (Array.isArray(data?.detail) && data.detail.length > 0) {
    return data.detail.map((item) => item.msg || "Invalid request parameter.").join(" ");
  }

  if (status === 413) {
    return "Uploaded image is too large. Please keep files under 10 MB.";
  }

  return `Request failed with status ${status}. Please try again.`;
}

/**
 * Build a full image URL from a backend relative path (e.g. "images/2050.jpg").
 */
export function getImageUrl(imagePath) {
  if (!imagePath) return "";
  if (imagePath.startsWith("http://") || imagePath.startsWith("https://")) {
    return imagePath;
  }
  const cleanPath = imagePath.replace(/^\/+/, "");
  return `${API_BASE_URL}/${cleanPath}`;
}

export async function checkHealth() {
  const response = await apiClient.get("/");
  return response.data;
}

export async function getCategories() {
  const response = await apiClient.get("/categories");
  return response.data;
}

export async function predictClothing(file) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await apiClient.post("/predict", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return response.data;
}

export async function recommendOutfit(
  file,
  { usage = "", gender = "", topN = 5, excludeProductId = null } = {}
) {
  const formData = new FormData();
  formData.append("file", file);

  const params = { top_n: topN };
  if (usage) params.usage = usage;
  if (gender) params.gender = gender;
  if (excludeProductId !== null && excludeProductId !== undefined) {
    params.exclude_product_id = excludeProductId;
  }

  const response = await apiClient.post("/recommend", formData, {
    params,
    headers: { "Content-Type": "multipart/form-data" },
  });

  const data = response.data;
  if (!data || !Array.isArray(data.recommendations)) {
    throw new Error("Received an unexpected response format from the server.");
  }
  return data;
}

export async function getProductById(productId) {
  const response = await apiClient.get(`/products/${productId}`);
  return response.data;
}
