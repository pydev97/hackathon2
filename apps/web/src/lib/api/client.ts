'use client';

import { useAuthStore } from '@/lib/auth/store';
import type { ApiError, TokenPair } from '@/lib/auth/types';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface RequestOptions extends Omit<RequestInit, 'body'> {
  /** Skip Authorization header. Use for login/register/refresh. */
  skipAuth?: boolean;
  /** Skip auto-refresh on 401. Use for refresh endpoint itself. */
  skipRefresh?: boolean;
  /** JSON body to send. Will be auto-stringified. */
  body?: unknown;
}

export class ApiClientError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
    public details?: Record<string, unknown>,
  ) {
    super(message);
    this.name = 'ApiClientError';
  }
}

let refreshPromise: Promise<string | null> | null = null;

/**
 * Refresh access token using refresh token.
 * Uses a singleton promise to prevent concurrent refresh calls.
 */
async function refreshAccessToken(): Promise<string | null> {
  if (refreshPromise) return refreshPromise;

  refreshPromise = (async () => {
    const { refreshToken, setAccessToken, clearAuth } =
      useAuthStore.getState();

    if (!refreshToken) {
      clearAuth();
      return null;
    }

    try {
      const response = await fetch(`${API_URL}/api/v1/auth/refresh`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refreshToken }),
      });

      if (!response.ok) {
        clearAuth();
        return null;
      }

      const tokens = (await response.json()) as TokenPair;
      setAccessToken(tokens.accessToken);
      // Update refresh token (rotation)
      useAuthStore.setState({ refreshToken: tokens.refreshToken });
      return tokens.accessToken;
    } catch {
      clearAuth();
      return null;
    } finally {
      refreshPromise = null;
    }
  })();

  return refreshPromise;
}

/**
 * Make an API request with automatic auth token handling.
 *
 * Features:
 *   - Auto-attach Bearer token (unless skipAuth)
 *   - Auto-refresh on 401 (unless skipRefresh)
 *   - Typed error handling via ApiClientError
 *   - JSON body auto-stringification
 */
export async function apiFetch<T = unknown>(
  path: string,
  options: RequestOptions = {},
): Promise<T> {
  const { skipAuth, skipRefresh, body, headers, ...rest } = options;

  const buildHeaders = (token: string | null): HeadersInit => ({
    'Content-Type': 'application/json',
    ...(token && !skipAuth ? { Authorization: `Bearer ${token}` } : {}),
    ...headers,
  });

  const makeRequest = async (token: string | null): Promise<Response> =>
    fetch(`${API_URL}${path}`, {
      ...rest,
      headers: buildHeaders(token),
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });

  let token = skipAuth ? null : useAuthStore.getState().accessToken;
  let response = await makeRequest(token);

  // Auto-refresh on 401
  if (response.status === 401 && !skipAuth && !skipRefresh) {
    const newToken = await refreshAccessToken();
    if (newToken) {
      response = await makeRequest(newToken);
    }
  }

  if (!response.ok) {
    let errorBody: ApiError | null = null;
    try {
      errorBody = (await response.json()) as ApiError;
    } catch {
      // Response not JSON
    }

    throw new ApiClientError(
      response.status,
      errorBody?.error?.code ?? 'UNKNOWN',
      errorBody?.error?.message ?? `Request failed: ${response.status}`,
      errorBody?.error?.details,
    );
  }

  // 204 No Content
  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}
