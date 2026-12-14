const BASE_URL = "/api";

async function request(endpoint, options = {}) {
  const response = await fetch(
    `${BASE_URL}${endpoint}`,
    {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
    }
  );

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const error = new Error(
      data?.detail ||
      data?.message ||
      `Request failed: ${response.status}`
    );

    error.status = response.status;
    error.data = data;

    throw error;
  }

  return data;
}

export function login(username, password) {
  return request("/auth/token/", {
    method: "POST",
    body: JSON.stringify({
      username,
      password,
    }),
  });
}

export function getTickets(accessToken) {
  return request("/tickets/", {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
  });
}

export function getStats(accessToken) {
  return request("/tickets/stats/", {
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
  });
}

export function createTicket(accessToken, ticket) {
  return request("/tickets/", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
    body: JSON.stringify(ticket),
  });
}

export function refreshAccessToken(refreshToken) {
  return request("/auth/token/refresh/", {
    method: "POST",
    body: JSON.stringify({
      refresh: refreshToken,
    }),
  });
}

export function logout(accessToken, refreshToken) {
  return request("/auth/logout/", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${accessToken}`,
    },
    body: JSON.stringify({
      refresh: refreshToken,
    }),
  });
}