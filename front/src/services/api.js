const API_BASE = "http://127.0.0.1:8000";

function getAuthHeaders() {
  const token = localStorage.getItem("token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

// Auth
export async function login(email, password) {
  const res = await fetch('http://127.0.0.1:8000/token', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ email: email, password: password })
});

  if (!res.ok) {
    const text = await res.text();
    console.error("Erreur API:", text);
    throw new Error("Identifiants invalides");
  }

  return res.json();
}
export async function register(email, password) {
    console.log("On essaye");
    
    console.log(JSON.stringify({ email, password }));
  const res = await fetch(`${API_BASE}/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email : email, password : password}),
  });
  if (!res.ok) throw new Error("Erreur lors de l'inscription");
  return res.json();
}

// Ecotrack API
export async function fetchEcotrackSummarize(params = {}) {
  const query = new URLSearchParams(params).toString();
  const res = await fetch(`${API_BASE}/ecotrack/summarize?${query}`, {
    headers: getAuthHeaders(),
  });
  if (!res.ok) throw new Error(`Erreur: ${res.status}`);
  return res.json();
}

export async function fetchMostPolluted() {
  const res = await fetch(`${API_BASE}/most_polluted`, { headers: getAuthHeaders() });
  if (!res.ok) throw new Error(`Erreur: ${res.status}`);
  return res.json();
}

export async function createOrUpdateEcotrack(data) {
  const res = await fetch(`${API_BASE}/ecotrack`, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...getAuthHeaders() },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error(`Erreur: ${res.status}`);
  return res.json();
}
