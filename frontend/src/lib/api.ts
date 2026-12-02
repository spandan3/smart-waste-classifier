const BASE_URL = (import.meta.env.VITE_API_URL ?? "http://localhost:8000").replace(/\/$/, "")

export interface Guidance {
  label: string
  bin: "recycling" | "landfill"
  bin_label: string
  tips: string[]
  fact: string
}

export interface Score {
  category: string
  label: string
  confidence: number
}

export interface ClassifyResult {
  category: string
  confidence: number
  uncertain: boolean
  scores: Score[]
  guidance: Guidance
}

export interface ModelInfo {
  model: string
  dataset: string
  validation: string
  classes: string[]
  n_valid: number
  accuracy_int8_onnx: number
  accuracy_original_fastai: number
  confusion_matrix: number[][]
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response
  try {
    res = await fetch(`${BASE_URL}${path}`, init)
  } catch {
    throw new Error(`Can't reach the API at ${BASE_URL}. Is the backend running?`)
  }
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || `Request failed (${res.status})`)
  }
  return res.json()
}

export const api = {
  classify: (image: Blob, filename: string) => {
    const form = new FormData()
    form.append("file", image, filename)
    return request<ClassifyResult>("/api/classify", { method: "POST", body: form })
  },
  model: () => request<ModelInfo>("/api/model"),
}
