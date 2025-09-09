const API_BASE = "http://localhost:8000";
const TOKEN_KEY = "jwt_token";

//Token helpers 
function setToken(t) { localStorage.setItem(TOKEN_KEY, t); }
function getToken() { return localStorage.getItem(TOKEN_KEY); }
function logout() { localStorage.removeItem(TOKEN_KEY); }
function guardAuthOrRedirect() {
  if (!getToken()) location.href = "/";
}
  
//Central fetch wrapper 
async function apiFetch(path, options = {}) {
  const token = getToken();
  const headers = { ...(options.headers || {}) };

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (res.status === 401) {
    logout();
    location.href = "/";
    throw new Error("Unauthorized – please log in again");
  }

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    return { ok: false, error: data.detail || res.statusText };
  }
  return { ok: true, data };
}

//API methods
async function register(email, password) {
  return apiFetch("/auth/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
}

async function shorten(original_url, expiry_days = 7) {
  return apiFetch("/shorten", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ original_url, expiry_days }),
  });
}

async function listMine() {
  return apiFetch("/my");
}

async function delUrl(id) {
  return apiFetch(`/${id}`, { method: "DELETE" });
}

async function login(email, password) {
  const res = await fetch(`${API_BASE}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password })
  });

  const data = await res.json();
  if (!res.ok) {
    return { ok: false, error: data.detail || "Login failed" };
  }

  setToken(data.access_token);
  return { ok: true, data };
}