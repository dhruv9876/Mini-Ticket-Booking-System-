// Thin wrapper around fetch for the Django API.
const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

let token = localStorage.getItem("token");
let onUnauthorized = () => {};

export function setToken(value) {
  token = value;
  if (value) localStorage.setItem("token", value);
  else localStorage.removeItem("token");
}

export function setUnauthorizedHandler(fn) {
  onUnauthorized = fn;
}

export class ApiError extends Error {
  constructor(status, data) {
    super(formatError(data));
    this.status = status;
  }
}

// Turns DRF error bodies like {"tickets": ["..."]} into one readable line.
function formatError(data) {
  if (!data) return "Something went wrong. Please try again.";
  if (typeof data === "string") return data;
  if (data.detail) return String(data.detail);
  return Object.entries(data)
    .map(([field, msgs]) => `${field}: ${[].concat(msgs).join(" ")}`)
    .join(" | ");
}

async function request(path, { method = "GET", body, params } = {}) {
  const url = new URL(BASE + path);
  Object.entries(params || {}).forEach(([key, value]) => {
    if (value !== "" && value != null) url.searchParams.set(key, value);
  });

  const res = await fetch(url, {
    method,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
  });

  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (res.status === 401 && token) onUnauthorized(); // expired session
  if (!res.ok) throw new ApiError(res.status, data);
  return data;
}

export const api = {
  register: (body) => request("/auth/register", { method: "POST", body }),
  login: (body) => request("/auth/login", { method: "POST", body }),
  searchEvents: (params) => request("/events/search", { params }),
  createEvent: (body) => request("/events", { method: "POST", body }),
  updateEvent: (id, body) => request(`/events/${id}`, { method: "PUT", body }),
  deleteEvent: (id) => request(`/events/${id}`, { method: "DELETE" }),
  addSeats: (id, seats) =>
    request(`/events/${id}/add-seats`, { method: "POST", body: { seats } }),
  book: (id, tickets) =>
    request(`/events/${id}/book`, { method: "POST", body: { tickets } }),
  myBookings: () => request("/bookings/me"),
  cancelBooking: (id) => request(`/bookings/${id}/cancel`, { method: "POST" }),
};
