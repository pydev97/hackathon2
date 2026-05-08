'use client';

import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';
import type { User } from './types';

interface AuthState {
  /** Access token kept in memory only (XSS-safe). */
  accessToken: string | null;
  /** Refresh token stored in localStorage so we can survive page reloads. */
  refreshToken: string | null;
  /** Current user info, persisted for fast UI render. */
  user: User | null;
  /** Whether the auth state has been hydrated from storage (SSR safety). */
  hasHydrated: boolean;

  setAuth: (params: {
    accessToken: string;
    refreshToken: string;
    user: User;
  }) => void;
  setAccessToken: (token: string) => void;
  setUser: (user: User) => void;
  clearAuth: () => void;
  setHasHydrated: (state: boolean) => void;
}

/**
 * Auth store.
 *
 * Security trade-off note for this demo:
 *   - Access token: in-memory only (cleared on tab close)
 *   - Refresh token: persisted in localStorage (vulnerable to XSS)
 *
 * For production, refresh token should be httpOnly cookie set by backend.
 * For demo simplicity, we use localStorage. Document this in your threat model.
 */
export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      accessToken: null,
      refreshToken: null,
      user: null,
      hasHydrated: false,

      setAuth: ({ accessToken, refreshToken, user }) =>
        set({ accessToken, refreshToken, user }),

      setAccessToken: (accessToken) => set({ accessToken }),

      setUser: (user) => set({ user }),

      clearAuth: () =>
        set({ accessToken: null, refreshToken: null, user: null }),

      setHasHydrated: (hasHydrated) => set({ hasHydrated }),
    }),
    {
      name: 'auth-storage',
      storage: createJSONStorage(() => localStorage),
      // Only persist refreshToken and user (not accessToken).
      partialize: (state) => ({
        refreshToken: state.refreshToken,
        user: state.user,
      }),
      onRehydrateStorage: () => (state) => {
        state?.setHasHydrated(true);
      },
    },
  ),
);
