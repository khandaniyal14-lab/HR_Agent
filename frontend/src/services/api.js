const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

export async function requestJson(path, options = {}, token = null) {
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      ...headers,
      ...(options.headers || {}),
    },
  });

  const contentType = response.headers.get('content-type') || '';
  const payload = contentType.includes('application/json')
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    throw new Error(payload?.detail || payload?.message || 'Request failed');
  }

  return payload;
}

// Email Integration APIs

export async function getEmailStatus(token) {
  return requestJson('/email/status', {}, token);
}

export async function disconnectEmail(token) {
  return requestJson('/email/disconnect', { method: 'DELETE' }, token);
}

export async function saveAuditEmail(email, token = null) {
  return requestJson(
    '/audit/email',
    {
      method: 'POST',
      body: JSON.stringify({ email }),
    },
    token,
  );
}

export async function getAuditEmail(token) {
  const response = await fetch(
    `${API_BASE_URL}/audit/email`,
    {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }
  );

  if (!response.ok) {
    throw new Error("Failed to load audit email");
  }

  return response.json();
}
