'use client';

import Link from 'next/link';
import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/lib/hooks/useAuth';

export default function HomePage() {
  const { isAuthenticated, isLoading } = useAuth();
  const router = useRouter();

  // Auto-redirect logged-in users to dashboard
  useEffect(() => {
    if (!isLoading && isAuthenticated) {
      router.push('/dashboard');
    }
  }, [isLoading, isAuthenticated, router]);

  if (isLoading) {
    return (
      <div
        className="flex min-h-screen items-center justify-center"
        role="status"
        aria-busy="true"
      >
        <span className="text-gray-500">Loading...</span>
      </div>
    );
  }

  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-8 p-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold">Welcome to my-awesome-app</h1>
        <p className="mt-2 text-gray-600">Get started by creating an account</p>
      </div>

      <div className="flex gap-4">
        <Link
          href="/login"
          className="rounded border border-gray-300 px-6 py-2 hover:bg-gray-50"
        >
          Sign in
        </Link>
        <Link
          href="/register"
          className="rounded bg-blue-600 px-6 py-2 text-white hover:bg-blue-700"
        >
          Create account
        </Link>
      </div>

      <p className="text-sm text-gray-500">
        Backend API:{' '}
        <a
          href="http://localhost:8000/docs"
          target="_blank"
          rel="noopener noreferrer"
          className="text-blue-600 hover:underline"
        >
          http://localhost:8000/docs
        </a>
      </p>
    </main>
  );
}
