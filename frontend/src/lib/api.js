const BASE = import.meta.env.VITE_API_BASE_URL ?? "";

// The deployed app can require a shared access code. Storage may be blocked, so never rely on it.
let code = "";
try { code = localStorage.getItem("accessCode") ?? ""; } catch { /* ignore */ }

async function request(path, options = {}, retry = true) {
  const headers = { ...options.headers, ...(code && { "X-Access-Code": encodeURIComponent(code) }) };
  const res = await fetch(`${BASE}${path}`, { ...options, headers });
  if (res.status === 401 && retry) {
    const entered = window.prompt("Enter the NoticeRadar access code");
    if (entered) {
      code = entered.trim();
      try { localStorage.setItem("accessCode", code); } catch { /* ignore */ }
      return request(path, options, false);
    }
  }
  const body = await res.json().catch(() => null);
  if (!res.ok || !body) throw new Error(body?.error ?? body?.message ?? "Cannot reach the server.");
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
export const pdfUrl = (id, page) =>
  `${BASE}/api/notices/${id}/pdf${code ? `?code=${encodeURIComponent(code)}` : ""}#page=${page ?? 1}`;
