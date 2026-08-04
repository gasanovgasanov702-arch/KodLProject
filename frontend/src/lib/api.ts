const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface Drug {
  id: string;
  trade_name: string;
  inn?: string;
  manufacturer?: string;
  company?: string;
  country?: string;
  dosage_form?: string;
  strength?: string;
  route?: string;
  pharmacologic_class?: string;
  atc_class?: string;
  color?: string;
  size?: string;
  imprint?: string;
  packaging_image_url?: string;
  tablet_image_url?: string;
  identifiers?: { identifier_type: string; value: string }[];
  ingredients?: { name: string; is_active: boolean; strength?: string }[];
  instructions?: Record<string, string | undefined>;
}

export interface IdentifyResponse {
  status: string;
  confidence?: number;
  quality_tips?: string[];
  candidates?: { drug_id: string; trade_name: string; inn?: string; confidence: number }[];
  drug?: Drug;
  ai_recommendation?: {
    summary: string;
    usual_use?: string;
    caution?: string;
    disclaimer: string;
  };
  scan_id?: string;
}

export interface SearchResponse {
  query: string;
  results: { id: string; trade_name: string; inn?: string; manufacturer?: string; strength?: string; score?: number }[];
  total: number;
  took_ms: number;
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, options);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json();
}

export const api = {
  identify: async (file: File): Promise<IdentifyResponse> => {
    const form = new FormData();
    form.append("file", file);
    return request("/api/v1/identify", { method: "POST", body: form });
  },

  search: (q: string, type?: string) =>
    request<SearchResponse>(`/api/v1/search?q=${encodeURIComponent(q)}${type ? `&type=${type}` : ""}`),

  getDrug: (id: string) => request<Drug>(`/api/v1/drugs/${id}`),

  getAnalogs: (id: string) => request<{ drug_id: string; analogs: Record<string, unknown[]> }>(`/api/v1/drugs/${id}/analogs`),

  compare: (a: string, b: string) =>
    request<{ drug_a: Drug; drug_b: Drug; fields: { field: string; value_a?: string; value_b?: string; is_different: boolean }[] }>(
      "/api/v1/drugs/compare",
      { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ drug_id_a: a, drug_id_b: b }) }
    ),

  checkInteractions: (drugIds: string[]) =>
    request<{ interactions: { drug_a: string; drug_b: string; severity: string; description: string }[]; ai_summary?: string; disclaimer: string }>(
      "/api/v1/interactions/check",
      { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ drug_ids: drugIds }) }
    ),

  searchByDisease: (disease: string) =>
    request<{ disease: string; drugs: SearchResponse["results"] }>(`/api/v1/search/disease/${encodeURIComponent(disease)}`),

  getHistory: () => request<unknown[]>("/api/v1/user/history"),
};
