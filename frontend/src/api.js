const API_BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(text || `HTTP ${res.status}`)
  }
  if (res.status === 204) return null
  return res.json()
}

export const api = {
  getHealth: () => request('/health'),
  getLatestBriefing: () => request('/briefings/latest'),
  getBriefingByDate: (date) => request(`/briefings/${encodeURIComponent(date)}`),
  getSavedPapers: () => request('/papers/saved'),
  updatePaper: (id, payload) =>
    request(`/papers/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    }),
  triggerIngest: (mode = 'live') =>
    request('/ingest', {
      method: 'POST',
      body: JSON.stringify({ mode }),
    }),
  getIngestStatus: (runId) => request(`/ingest/status/${runId}`),
  getLatestIngest: () => request('/ingest/latest'),
  getPdfUrl: (date) => `${API_BASE}/briefings/${encodeURIComponent(date)}/pdf`,
}
