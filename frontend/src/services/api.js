const RAW_BASE = import.meta.env.VITE_API_URL || "/api";
export const API_BASE = RAW_BASE.replace(/\/$/, "");

const ACCESS_KEY = "kunai_access";
const REFRESH_KEY = "kunai_refresh";

export function getToken() {
  return localStorage.getItem(ACCESS_KEY) || "";
}

export function setTokens(access, refresh) {
  if (access) localStorage.setItem(ACCESS_KEY, access);
  if (refresh) localStorage.setItem(REFRESH_KEY, refresh);
}

export function clearTokens() {
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
}

let refreshing = null;

async function refreshAccess() {
  const refresh = localStorage.getItem(REFRESH_KEY);
  if (!refresh) throw new Error("Sessiya tugagan");
  if (!refreshing) {
    refreshing = fetch(`${API_BASE}/accounts/auth/refresh/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh }),
    })
      .then(async (response) => {
        if (!response.ok) throw new Error("Sessiya tugagan");
        const data = await response.json();
        setTokens(data.access, data.refresh);
        return data.access;
      })
      .finally(() => {
        refreshing = null;
      });
  }
  return refreshing;
}

export class ApiError extends Error {
  constructor(message, status, data) {
    super(message);
    this.status = status;
    this.data = data;
  }
}

export async function api(path, options = {}) {
  const { method = "GET", body, form, retry = true, headers: extraHeaders } = options;
  const headers = { ...(extraHeaders || {}) };
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  let payload;
  if (form) {
    payload = form;
  } else if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }

  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, { method, headers, body: payload });
  } catch {
    throw new ApiError(
      "Serverga ulanib bo‘lmadi. Internet aloqasini tekshiring.",
      0,
      null
    );
  }

  if (response.status === 401 && retry && !path.includes("/auth/")) {
    try {
      await refreshAccess();
      return api(path, { ...options, retry: false });
    } catch {
      clearTokens();
    }
  }

  let data = null;
  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    data = await response.json().catch(() => null);
  }

  if (!response.ok) {
    const detail = data?.detail || "So‘rovni bajarish imkonsiz. Qayta urinib ko‘ring.";
    throw new ApiError(detail, response.status, data);
  }
  return data;
}

export function absoluteMedia(url) {
  if (!url) return null;
  if (url.startsWith("http")) return url;
  if (API_BASE.startsWith("http")) {
    const base = API_BASE.replace(/\/api$/, "");
    return `${base}${url}`;
  }
  return url;
}
