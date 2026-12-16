
import Cookies from "js-cookie";

// Backend URL
// Local development: http://127.0.0.1:8001
// Production: Vercel environment variable VITE_API_BASE_URL
export const BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8001"
).replace(/\/$/, "");

// Build complete API URL
export const apiUrl = (path) => `${BASE_URL}${path}`;

// Cookie names
const ACCESS = "jwt_token";
const REFRESH = "refresh_token";

// Get tokens
export const getAccessToken = () => Cookies.get(ACCESS);
export const getRefreshToken = () => Cookies.get(REFRESH);

// Save tokens
export const saveTokens = (accessToken, refreshToken) => {
  const cookieOptions = {
    sameSite: "lax",
    secure: import.meta.env.PROD
  };

  Cookies.set(ACCESS, accessToken, cookieOptions);
  Cookies.set(REFRESH, refreshToken, cookieOptions);
};

// Clear tokens
export const clearTokens = () => {
  Cookies.remove(ACCESS);
  Cookies.remove(REFRESH);
};

// Common API request function
export async function apiFetch(path, options = {}) {
  const headers = {
    ...(options.headers || {})
  };

  // Add JSON content type except for FormData
  if (!(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }

  // Add JWT access token
  const token = getAccessToken();

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  // Send request
  const response = await fetch(apiUrl(path), {
    ...options,
    headers
  });

  // Handle empty responses
  if (response.status === 204 || response.status === 205) {
    return {
      response,
      data: null
    };
  }

  // Parse response
  const data = await response.json().catch(() => ({}));

  // Handle errors
  if (!response.ok) {
    const error = new Error(
      data.detail || data.message || "Request failed"
    );

    error.status = response.status;
    error.data = data;

    throw error;
  }

  return {
    response,
    data
  };
}

// Get today's date in YYYY-MM-DD format
export const todayISO = () => {
  const d = new Date();

  const p = (n) => String(n).padStart(2, "0");

  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
};
