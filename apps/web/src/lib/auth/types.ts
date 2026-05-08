/**
 * Shared types for authentication.
 * In production, these should be auto-generated from OpenAPI:
 *   pnpm generate:types
 *
 * For now, we hand-write them to match the backend API.
 */

export type UserRole = 'admin' | 'employee' | 'kitchen';

export interface User {
  id: string;
  email: string;
  role: UserRole;
  createdAt: string;
}

export interface TokenPair {
  accessToken: string;
  refreshToken: string;
  tokenType: string;
  expiresIn: number;
}

export interface AuthResponse {
  user: User;
  tokens: TokenPair;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
}

export interface ApiError {
  error: {
    code: string;
    message: string;
    details?: Record<string, unknown>;
    requestId?: string;
  };
}
