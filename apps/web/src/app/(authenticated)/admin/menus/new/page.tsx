'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { apiFetch, ApiClientError } from '@/lib/api/client';
import { FormInput } from '@/components/ui/FormInput';
import type { Menu } from '@/types/menu';

export default function NewMenuPage() {
  const router = useRouter();
  const [date, setDate] = useState('');
  const [cutoffTime, setCutoffTime] = useState('10:00');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!date) return;

    setSubmitting(true);
    setError(null);
    try {
      const menu = await apiFetch<Menu>('/api/v1/menus', {
        method: 'POST',
        body: { date, cutoffTime },
      });
      router.push(`/admin/menus/${menu.id}`);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : 'Failed to create menu');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">New Menu</h1>

      {error && (
        <div className="rounded border border-red-200 bg-red-50 p-4 text-sm text-red-700" role="alert">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="max-w-md space-y-4 rounded border bg-white p-6 shadow-sm">
        <FormInput
          label="Date"
          type="date"
          name="date"
          value={date}
          onChange={(e) => setDate(e.target.value)}
          required
        />
        <FormInput
          label="Cutoff Time"
          type="time"
          name="cutoffTime"
          value={cutoffTime}
          onChange={(e) => setCutoffTime(e.target.value)}
          required
        />
        <button
          type="submit"
          disabled={submitting || !date}
          className="w-full rounded bg-blue-600 py-2 text-white hover:bg-blue-700 disabled:opacity-50"
        >
          {submitting ? 'Creating...' : 'Create Menu'}
        </button>
      </form>
    </div>
  );
}
