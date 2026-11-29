import {
  mockAreas,
  mockBranchesForCurrentUser,
  mockHealth,
  mockLogin,
  mockLogout,
  mockMe,
  mockUsers,
} from "@/lib/mock";
import type {
  Area,
  AuthUser,
  Branch,
  Health,
  Me,
  TokenResponse,
} from "@/lib/types";

const BASE = import.meta.env.VITE_API_BASE_URL ?? "/api/v1";
const USE_MOCK = import.meta.env.VITE_USE_MOCK === "true";

export const ACCESS_KEY = "geprek.access";
export const REFRESH_KEY = "geprek.refresh";

export class ApiError extends Error {
  status: number;
  code: string;
  details?: unknown;

  constructor(status: number, code: string, message: string, details?: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

let refreshPromise: Promise<boolean> | null = null;

async function refreshAccessToken(): Promise<boolean> {
  if (refreshPromise) return refreshPromise;
  refreshPromise = (async () => {
    const refresh = localStorage.getItem(REFRESH_KEY);
    if (!refresh) return false;
    const response = await fetch(`${BASE}/auth/refresh`, {
      method: "POST",
      headers: { Authorization: `Bearer ${refresh}` },
    });
    if (!response.ok) return false;
    const data = (await response.json()) as TokenResponse;
    localStorage.setItem(ACCESS_KEY, data.access_token);
    localStorage.setItem(REFRESH_KEY, data.refresh_token);
    return true;
  })().finally(() => {
    refreshPromise = null;
  });
  return refreshPromise;
}

async function request<T>(
  path: string,
  init: RequestInit = {},
  retry = true,
): Promise<T> {
  const headers = new Headers(init.headers);
  if (init.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  const token = localStorage.getItem(ACCESS_KEY);
  if (token) headers.set("Authorization", `Bearer ${token}`);

  const response = await fetch(`${BASE}${path}`, { ...init, headers });

  if (response.status === 401 && retry) {
    const refreshed = await refreshAccessToken();
    if (refreshed) return request<T>(path, init, false);
    localStorage.removeItem(ACCESS_KEY);
    localStorage.removeItem(REFRESH_KEY);
  }

  const text = await response.text();
  const body = text ? JSON.parse(text) : null;

  if (!response.ok) {
    const error = body?.error;
    throw new ApiError(
      response.status,
      error?.code ?? "http_error",
      error?.message ?? "Permintaan gagal",
      error?.details,
    );
  }

  return body as T;
}

export const api = {
  loginStaff(email: string, password: string): Promise<TokenResponse> {
    if (USE_MOCK) return Promise.resolve(mockLogin(email, password));
    return request<TokenResponse>("/auth/staff/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
  },

  me(): Promise<Me> {
    if (USE_MOCK) return Promise.resolve(mockMe());
    return request<Me>("/auth/me");
  },

  health(): Promise<Health> {
    if (USE_MOCK) return Promise.resolve(mockHealth);
    return request<Health>("/health");
  },

  areas(): Promise<Area[]> {
    if (USE_MOCK) return Promise.resolve(mockAreas);
    return request<Area[]>("/areas");
  },

  branches(): Promise<Branch[]> {
    if (USE_MOCK) return Promise.resolve(mockBranchesForCurrentUser());
    return request<Branch[]>("/branches");
  },

  users(): Promise<AuthUser[]> {
    if (USE_MOCK) return Promise.resolve(mockUsers);
    return request<AuthUser[]>("/users");
  },

  logout() {
    if (USE_MOCK) mockLogout();
    localStorage.removeItem(ACCESS_KEY);
    localStorage.removeItem(REFRESH_KEY);
  },
};

export { USE_MOCK };
