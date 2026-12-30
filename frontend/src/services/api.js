const BASE_URL = import.meta.env.VITE_API_URL || "/api";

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

export function getTickets(
  accessToken,
  page = 1,
  search = "",
  status = "ALL"
) {
  const params = new URLSearchParams();

  params.set("page", page);

  if (search.trim()) {
    params.set("search", search.trim());
  }

  if (status !== "ALL") {
    params.set("status", status);
  }

  return request(`/tickets/?${params.toString()}`, {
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

export async function getCurrentUser(accessToken) {
    const response = await fetch(`${BASE_URL}/auth/me/`, {
        headers: {
            Authorization: `Bearer ${accessToken}`,
        },
    });

    if (!response.ok) {
        throw new Error("Failed to fetch user profile");
    }

    return response.json();
}

export async function assignTicket(
    accessToken, ticketId, agentId, teamId
) {
    const response = await fetch(
        `${BASE_URL}/tickets/${ticketId}/assign/`,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                Authorization: `Bearer ${accessToken}`,
            },
            body: JSON.stringify({
                agent_id: Number(agentId),
                team_id: Number(teamId),
            }),
        }
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(JSON.stringify(data));
    }

    return data;
}


export async function updateTicketStatus(
    accessToken, ticketId, newStatus
) {
    const response = await fetch(
        `${BASE_URL}/tickets/${ticketId}/change-status/`,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                Authorization: `Bearer ${accessToken}`,
            },
            body: JSON.stringify({
                status: newStatus,
            }),
        }
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(JSON.stringify(data));
    }

    return data;
}

export async function getAssignmentOptions(accessToken) {
    const response = await fetch(
        `${BASE_URL}/auth/assignment-options/`,
        {
            headers: {
                Authorization: `Bearer ${accessToken}`,
            },
        }
    );

    if (!response.ok) {
        throw new Error("Failed to fetch assignment options");
    }

    return response.json();
}

export async function getComments(accessToken, ticketId) {
    const response = await fetch(
        `${BASE_URL}/tickets/${ticketId}/comments/`,
        {
            headers: {
                Authorization: `Bearer ${accessToken}`,
            },
        }
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(JSON.stringify(data));
    }

    return data;
}


export async function addComment(
    accessToken, ticketId, message
) {
    const response = await fetch(
        `${BASE_URL}/tickets/${ticketId}/comments/`,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                Authorization: `Bearer ${accessToken}`,
            },
            body: JSON.stringify({ message }),
        }
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(JSON.stringify(data));
    }

    return data;
}


export function register(userData) {
  return request("/auth/register/", {
    method: "POST",
    body: JSON.stringify(userData),
  });
}