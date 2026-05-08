'use client';

import { useState } from 'react';
import Link from 'next/link';
import { useRegister } from '@/lib/hooks/useAuth';
import { registerSchema } from '@/lib/validation/auth';
import { ApiClientError } from '@/lib/api/client';
import { FormInput } from '@/components/ui/FormInput';

export default function RegisterPage() {
  const register = useRegister();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [errors, setErrors] = useState<{
    email?: string;
    password?: string;
    general?: string;
  }>({});
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrors({});

    const result = registerSchema.safeParse({ email, password });
    if (!result.success) {
      const fieldErrors: typeof errors = {};
      for (const issue of result.error.issues) {
        const field = issue.path[0] as keyof typeof errors;
        if (field) fieldErrors[field] = issue.message;
      }
      setErrors(fieldErrors);
      return;
    }

    setLoading(true);
    try {
      await register(result.data);
    } catch (err) {
      if (err instanceof ApiClientError) {
        if (err.code === 'USER_ALREADY_EXISTS') {
          setErrors({ email: 'Email already registered' });
        } else {
          setErrors({ general: err.message });
        }
      } else {
        setErrors({
          general: err instanceof Error ? err.message : 'Registration failed',
        });
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="flex min-h-screen items-center justify-center p-8">
      <form
        onSubmit={handleSubmit}
        className="w-full max-w-sm space-y-4 rounded border p-6 shadow"
        noValidate
      >
        <h1 className="text-2xl font-bold">Create account</h1>

        <FormInput
          label="Email"
          name="email"
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          disabled={loading}
          error={errors.email}
          autoComplete="email"
          required
        />

        <FormInput
          label="Password"
          name="password"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          disabled={loading}
          error={errors.password}
          autoComplete="new-password"
          required
        />
        <p className="text-xs text-gray-500">Minimum 8 characters</p>

        {errors.general && (
          <p className="text-sm text-red-600" role="alert">
            {errors.general}
          </p>
        )}

        <button
          type="submit"
          disabled={loading}
          className="w-full rounded bg-blue-600 px-4 py-2 text-white hover:bg-blue-700 disabled:opacity-50"
        >
          {loading ? 'Creating account...' : 'Create account'}
        </button>

        <p className="text-center text-sm text-gray-600">
          Already have an account?{' '}
          <Link href="/login" className="text-blue-600 hover:underline">
            Sign in
          </Link>
        </p>
      </form>
    </main>
  );
}
