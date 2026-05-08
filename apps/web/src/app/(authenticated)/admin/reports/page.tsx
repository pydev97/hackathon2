'use client';

import { useCallback, useEffect, useState } from 'react';
import { apiFetch, ApiClientError } from '@/lib/api/client';
import type { MonthlyReportResponse } from '@/types/order';

export default function ReportsPage() {
  const now = new Date();
  const [month, setMonth] = useState(now.getMonth() + 1);
  const [year, setYear] = useState(now.getFullYear());
  const [data, setData] = useState<MonthlyReportResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchReport = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await apiFetch<MonthlyReportResponse>(
        `/api/v1/reports/monthly?month=${month}&year=${year}`,
      );
      setData(result);
    } catch (e) {
      setError(e instanceof ApiClientError ? e.message : 'Failed to load report');
    } finally {
      setLoading(false);
    }
  }, [month, year]);

  useEffect(() => { fetchReport(); }, [fetchReport]);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold">Monthly Report</h1>
        <div className="flex items-center gap-2">
          <select
            value={month}
            onChange={(e) => setMonth(Number(e.target.value))}
            className="rounded border px-3 py-1.5 text-sm"
            aria-label="Month"
          >
            {Array.from({ length: 12 }, (_, i) => (
              <option key={i + 1} value={i + 1}>
                {new Date(2000, i).toLocaleString('default', { month: 'long' })}
              </option>
            ))}
          </select>
          <select
            value={year}
            onChange={(e) => setYear(Number(e.target.value))}
            className="rounded border px-3 py-1.5 text-sm"
            aria-label="Year"
          >
            {[2025, 2026, 2027].map((y) => (
              <option key={y} value={y}>{y}</option>
            ))}
          </select>
        </div>
      </div>

      {error && (
        <div className="rounded border border-red-200 bg-red-50 p-4 text-sm text-red-700" role="alert">
          {error}
          <button type="button" onClick={fetchReport} className="ml-2 underline">Retry</button>
        </div>
      )}

      {loading && (
        <div className="space-y-4" role="status" aria-busy="true">
          <div className="h-32 animate-pulse rounded bg-gray-200" />
          <div className="h-64 animate-pulse rounded bg-gray-200" />
        </div>
      )}

      {!loading && data && (
        <>
          {/* Summary cards */}
          <div className="grid grid-cols-3 gap-4">
            <div className="rounded border bg-white p-4 shadow-sm">
              <p className="text-sm text-gray-500">Total Amount</p>
              <p className="text-2xl font-bold">{Number(data.totalAmount).toLocaleString()} VND</p>
            </div>
            <div className="rounded border bg-white p-4 shadow-sm">
              <p className="text-sm text-gray-500">Total Portions</p>
              <p className="text-2xl font-bold">{data.totalPortions}</p>
            </div>
            <div className="rounded border bg-white p-4 shadow-sm">
              <p className="text-sm text-gray-500">Employees</p>
              <p className="text-2xl font-bold">{data.perEmployee.length}</p>
            </div>
          </div>

          {/* Top 5 items */}
          <div className="rounded border bg-white shadow-sm">
            <div className="border-b px-4 py-3">
              <h2 className="font-semibold">Top 5 Items</h2>
            </div>
            {data.topItems.length === 0 ? (
              <div className="p-8 text-center text-gray-500">No data</div>
            ) : (
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b bg-gray-50 text-left text-gray-500">
                    <th className="px-4 py-3">#</th>
                    <th className="px-4 py-3">Item</th>
                    <th className="px-4 py-3 text-right">Qty</th>
                    <th className="px-4 py-3 text-right">Amount</th>
                  </tr>
                </thead>
                <tbody>
                  {data.topItems.map((item, i) => (
                    <tr key={item.menuItemName} className="border-b">
                      <td className="px-4 py-3">{i + 1}</td>
                      <td className="px-4 py-3 font-medium">{item.menuItemName}</td>
                      <td className="px-4 py-3 text-right">{item.totalQuantity}</td>
                      <td className="px-4 py-3 text-right">
                        {Number(item.totalAmount).toLocaleString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>

          {/* Per employee */}
          <div className="rounded border bg-white shadow-sm">
            <div className="border-b px-4 py-3">
              <h2 className="font-semibold">Spending per Employee</h2>
            </div>
            {data.perEmployee.length === 0 ? (
              <div className="p-8 text-center text-gray-500">No data</div>
            ) : (
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b bg-gray-50 text-left text-gray-500">
                    <th className="px-4 py-3">Email</th>
                    <th className="px-4 py-3 text-right">Orders</th>
                    <th className="px-4 py-3 text-right">Total</th>
                  </tr>
                </thead>
                <tbody>
                  {data.perEmployee.map((emp) => (
                    <tr key={emp.userId} className="border-b">
                      <td className="px-4 py-3">{emp.email}</td>
                      <td className="px-4 py-3 text-right">{emp.orderCount}</td>
                      <td className="px-4 py-3 text-right">
                        {Number(emp.totalAmount).toLocaleString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </>
      )}
    </div>
  );
}
