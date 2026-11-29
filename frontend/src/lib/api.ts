export const API_BASE_URL = (
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000"
).replace(/\/$/, "");

// Laptop data from FastAPI
export interface Laptop {
  id: number;
  shop_id: number;
  title: string;
  brand: string;
  model_name: string;
  processor: string;
  ram_gb: number;
  storage_gb: number;
  gpu: string | null;
  condition: string;
  description: string | null;
  asking_price: string;
  stock: number;
  status: string;
  image_url: string | null;
  created_at: string;
}

// Recommendation response
export interface RecommendationItem {
  laptop: Laptop;
  match_score: number;
  reasons: string[];
}

export interface RecommendationResponse {
  total_recommended: number;
  currency: string;
  algorithm: string;
  results: RecommendationItem[];
}

// Format BDT price
export function formatPrice(price: string | number) {
  return `৳${Number(price).toLocaleString("en-BD")}`;
}

// Resolve product image URL
export function getImageUrl(imageUrl: string | null) {
  if (!imageUrl?.startsWith("/uploads/laptops/")) {
    return null;
  }

  return `${API_BASE_URL}${imageUrl}`;
}

// Reusable GET request
export async function apiGet<T>(
  endpoint: string,
  signal?: AbortSignal,
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method: "GET",
    cache: "no-store",
    signal,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => null);

    throw new Error(
      typeof errorData?.detail === "string"
        ? errorData.detail
        : `API request failed: ${response.status}`,
    );
  }

  return response.json() as Promise<T>;
}
