'use client';

import { useCallback, useEffect, useState } from 'react';
import { apiFetch, ApiClientError } from '@/lib/api/client';
import type { KitchenListResponse } from '@/types/order';

export default function KitchenPage() {
  const [data, setData] = useState<KitchenListResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchList = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await apiFetch<KitchenListResponse>('/api/v1/kitchen/today');
      setData(result);
    } catch (e) {
      setError(e instanceof ApiClientError ? e.message : 'Failed to load kitchen list');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchList(); }, [fetchList]);

  if (loading) {
    return (
      <div className="space-y-4" role="status" aria-busy="true">
        <div className="h-8 w-48 animate-pulse rounded bg-gray-200" />
        <div className="h-64 animate-pulse rounded bg-gray-200" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Kitchen List</h1>
        <p className="mt-1 text-gray-600">
          {data ? `Date: ${data.date}` : 'No menu today'}
        </p>
      </div>

      {error && (
        <div className="rounded border border-red-200 bg-red-50 p-4 text-sm text-red-700" role="alert">
          {error}
          <button type="button" onClick={fetchList} className="ml-2 underline">Retry</button>
        </div>
      )}

      <div className="rounded border bg-white shadow-sm">
        {!data || data.items.length === 0 ? (
          <div className="p-8 text-center text-gray-500">
            Nothing to cook today.
          </div>
        ) : (
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b bg-gray-50 text-left text-gray-500">
                <th className="px-4 py-3">Item</th>
                <th className="px-4 py-3 text-right">Total Portions</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((item) => (
                <tr key={item.menuItemName} className="border-b">
                  <td className="px-4 py-3 font-medium">{item.menuItemName}</td>
                  <td className="px-4 py-3 text-right text-lg font-semibold">
                    {item.totalQuantity}
                  </td>
                </tr>
              ))}
            </tbody>
            <tfoot>
              <tr className="font-semibold">
                <td className="px-4 py-3">Grand Total</td>
                <td className="px-4 py-3 text-right text-lg">
                  {data.items.reduce((sum, i) => sum + i.totalQuantity, 0)}
                </td>
              </tr>
            </tfoot>
          </table>
        )}
      </div>
    </div>
  );
}
