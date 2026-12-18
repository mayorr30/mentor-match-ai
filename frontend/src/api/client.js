const TOKEN_KEY = 'mentormatch_token';

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (token) => localStorage.setItem(TOKEN_KEY, token);
export const clearToken = () => localStorage.removeItem(TOKEN_KEY);

async function request(path, options = {}) {
  const token = getToken();
  const headers = {
    ...(options.body && !(options.body instanceof URLSearchParams)
      ? { 'Content-Type': 'application/json' }
      : {}),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  const res = await fetch(path, { ...options, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Ошибка запроса к серверу' }));
    throw new Error(err.detail || 'Ошибка API');
  }
  return res.json();
}

export const api = {
  register: (data) => request('/api/auth/register', { method: 'POST', body: JSON.stringify(data) }),
  login: (email, password) => {
    const body = new URLSearchParams({ username: email, password });
    return request('/api/auth/login', { method: 'POST', body });
  },
  demoLogin: (userId) => request(`/api/auth/demo-login/${userId}`, { method: 'POST' }),
  getMe: () => request('/api/auth/me'),
  getDemoUsers: () => request('/api/users/demo-list?limit=10'),
  updateMe: (data) => request('/api/users/me', { method: 'PUT', body: JSON.stringify(data) }),
  getSkills: () => request('/api/skills'),
  suggestSkills: (text) =>
    request('/api/skills/suggest', { method: 'POST', body: JSON.stringify({ text, top_k: 5 }) }),
  getMatches: (skillId = '') => {
    const query = skillId ? `?skill_id=${skillId}` : '';
    return request(`/api/matches${query}`);
  },
};