'use client';

import { useCallback } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/lib/auth/store';
import { apiFetch } from '@/lib/api/client';
import type {
  AuthResponse,
  LoginRequest,
  RegisterRequest,
  User,
} from '@/lib/auth/types';

/**
 * Get current auth state.
 */
export function useAuth() {
  const accessToken = useAuthStore((s) => s.accessToken);
  const refreshToken = useAuthStore((s) => s.refreshToken);
  const user = useAuthStore((s) => s.user);
  const hasHydrated = useAuthStore((s) => s.hasHydrated);

  return {
    user,
    isAuthenticated: !!user && (!!accessToken || !!refreshToken),
    isLoading: !hasHydrated,
  };
}

/**
 * Login mutation.
 *
 * Returns a function that performs login. Caller should handle errors.
 */
export function useLogin() {
  const setAuth = useAuthStore((s) => s.setAuth);
  const router = useRouter();

  return useCallback(
    async (input: LoginRequest, options?: { redirectTo?: string }) => {
      const response = await apiFetch<AuthResponse>('/api/v1/auth/login', {
        method: 'POST',
        body: input,
        skipAuth: true,
      });

      setAuth({
        accessToken: response.tokens.accessToken,
        refreshToken: response.tokens.refreshToken,
        user: response.user,
      });

      router.push((options?.redirectTo ?? '/dashboard') as never);
      router.refresh();

      return response;
    },
    [setAuth, router],
  );
}

/**
 * Register mutation.
 */
export function useRegister() {
  const setAuth = useAuthStore((s) => s.setAuth);
  const router = useRouter();

  return useCallback(
    async (input: RegisterRequest, options?: { redirectTo?: string }) => {
      const response = await apiFetch<AuthResponse>('/api/v1/auth/register', {
        method: 'POST',
        body: input,
        skipAuth: true,
      });

      setAuth({
        accessToken: response.tokens.accessToken,
        refreshToken: response.tokens.refreshToken,
        user: response.user,
      });

      router.push((options?.redirectTo ?? '/dashboard') as never);
      router.refresh();

      return response;
    },
    [setAuth, router],
  );
}

/**
 * Logout mutation.
 *
 * Calls backend to revoke refresh token, then clears local state.
 * Always clears local state even if backend call fails.
 */
export function useLogout() {
  const refreshToken = useAuthStore((s) => s.refreshToken);
  const clearAuth = useAuthStore((s) => s.clearAuth);
  const router = useRouter();

  return useCallback(async () => {
    if (refreshToken) {
      try {
        await apiFetch('/api/v1/auth/logout', {
          method: 'POST',
          body: { refreshToken },
        });
      } catch {
        // Ignore - we still want to clear local state
      }
    }

    clearAuth();
    router.push('/login' as never);
    router.refresh();
  }, [refreshToken, clearAuth, router]);
}

/**
 * Fetch current user info from /me endpoint.
 * Useful for refreshing user data after profile updates.
 */
export function useFetchCurrentUser() {
  const setUser = useAuthStore((s) => s.setUser);

  return useCallback(async () => {
    const user = await apiFetch<User>('/api/v1/auth/me');
    setUser(user);
    return user;
  }, [setUser]);
}
