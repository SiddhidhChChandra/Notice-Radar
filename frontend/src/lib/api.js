const BASE = import.meta.env.VITE_API_BASE_URL ?? "";

async function request(path, options) {
  const res = await fetch(`${BASE}${path}`, options);
  const body = await res.json().catch(() => null);
  if (!res.ok || !body) throw new Error(body?.error ?? "Cannot reach the backend. Is local_server.py running?");
  return body;
}

export const getDashboard = () => request("/api/dashboard");
export const uploadNotice = (file) =>
  request("/api/notices", {
    method: "POST",
    headers: { "Content-Type": "application/pdf", "X-Filename": encodeURIComponent(file.name) },
    body: file,
  });
export const updateDeadline = (d, changes) =>
  request(`/api/notices/${d.notice_id}/deadlines/${d.id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(changes),
  });
export const deleteNotice = (id) => request(`/api/notices/${id}`, { method: "DELETE" });
export const pdfUrl = (id, page) => `${BASE}/api/notices/${id}/pdf#page=${page ?? 1}`;
