'use client';

import { useCallback, useEffect, useState } from 'react';
import { useAuth } from '@/lib/hooks/useAuth';
import { apiFetch, ApiClientError } from '@/lib/api/client';
import type { TodayMenuResponse, PlaceOrderRequest } from '@/types/order';

export default function DashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState<TodayMenuResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [selectedItems, setSelectedItems] = useState<Record<string, number>>({});

  const fetchMenu = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await apiFetch<TodayMenuResponse>('/api/v1/orders/menus/today');
      setData(result);
    } catch (e) {
      setError(e instanceof ApiClientError ? e.message : 'Failed to load menu');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchMenu(); }, [fetchMenu]);

  if (!user) return null;

  const toggleItem = (itemId: string) => {
    setSelectedItems((prev) => {
      const next = { ...prev };
      if (next[itemId]) {
        delete next[itemId];
      } else {
        next[itemId] = 1;
      }
      return next;
    });
  };

  const setQuantity = (itemId: string, qty: number) => {
    if (qty < 1) return;
    setSelectedItems((prev) => ({ ...prev, [itemId]: qty }));
  };

  const placeOrder = async () => {
    const items = Object.entries(selectedItems).map(([menuItemId, quantity]) => ({
      menuItemId,
      quantity,
    }));
    if (items.length === 0) return;

    setSubmitting(true);
    setError(null);
    try {
      await apiFetch<unknown>('/api/v1/orders', {
        method: 'POST',
        body: { items } satisfies PlaceOrderRequest,
      });
      setSelectedItems({});
      await fetchMenu();
    } catch (e) {
      setError(e instanceof ApiClientError ? e.message : 'Failed to place order');
    } finally {
      setSubmitting(false);
    }
  };

  const cancelOrder = async (orderId: string) => {
    setSubmitting(true);
    setError(null);
    try {
      await apiFetch<unknown>(`/api/v1/orders/${orderId}/cancel`, { method: 'POST' });
      await fetchMenu();
    } catch (e) {
      setError(e instanceof ApiClientError ? e.message : 'Failed to cancel order');
    } finally {
      setSubmitting(false);
    }
  };

  const calculateTotal = () => {
    if (!data) return 0;
    return Object.entries(selectedItems).reduce((sum, [itemId, qty]) => {
      const item = data.items.find((i) => i.id === itemId);
      return sum + (item ? Number(item.price) * qty : 0);
    }, 0);
  };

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
        <h1 className="text-3xl font-bold">Today&apos;s Menu</h1>
        <p className="mt-1 text-gray-600">
          {data?.menu
            ? `${data.menu.date} — Cutoff: ${data.menu.cutoffTime}`
            : 'No menu available today'}
        </p>
      </div>

      {error && (
        <div className="rounded border border-red-200 bg-red-50 p-4 text-sm text-red-700" role="alert">
          {error}
        </div>
      )}

      {!data?.menu && (
        <div className="rounded border bg-white p-8 text-center text-gray-500">
          No menu has been set for today. Check back later.
        </div>
      )}

      {data?.menu && data.myOrder && (
        <div className="rounded border bg-white p-6 shadow-sm">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">My Order</h2>
            <span className={`rounded px-2 py-0.5 text-xs ${
              data.myOrder.status === 'placed'
                ? 'bg-green-100 text-green-700'
                : 'bg-gray-100 text-gray-600'
            }`}>
              {data.myOrder.status}
            </span>
          </div>
          <table className="mt-4 w-full text-sm">
            <thead>
              <tr className="border-b text-left text-gray-500">
                <th className="pb-2">Item</th>
                <th className="pb-2 text-right">Qty</th>
                <th className="pb-2 text-right">Price</th>
                <th className="pb-2 text-right">Subtotal</th>
              </tr>
            </thead>
            <tbody>
              {data.myOrder.items.map((item) => (
                <tr key={item.id} className="border-b">
                  <td className="py-2">{item.menuItemName}</td>
                  <td className="py-2 text-right">{item.quantity}</td>
                  <td className="py-2 text-right">{Number(item.unitPrice).toLocaleString()}</td>
                  <td className="py-2 text-right">
                    {(Number(item.unitPrice) * item.quantity).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
            <tfoot>
              <tr className="font-semibold">
                <td colSpan={3} className="pt-2 text-right">Total:</td>
                <td className="pt-2 text-right">
                  {Number(data.myOrder.totalAmount).toLocaleString()}
                </td>
              </tr>
            </tfoot>
          </table>
          {data.menu.status === 'open' && data.myOrder.status === 'placed' && (
            <button
              type="button"
              onClick={() => cancelOrder(data.myOrder!.id)}
              disabled={submitting}
              className="mt-4 rounded border border-red-300 px-4 py-2 text-sm text-red-600 hover:bg-red-50 disabled:opacity-50"
            >
              {submitting ? 'Cancelling...' : 'Cancel Order'}
            </button>
          )}
        </div>
      )}

      {data?.menu && !data.myOrder && user.role === 'employee' && (
        <div className="rounded border bg-white p-6 shadow-sm">
          <h2 className="text-lg font-semibold">
            {data.menu.status === 'locked' ? 'Menu (Locked)' : 'Select Items'}
          </h2>

          {data.menu.status === 'locked' && (
            <p className="mt-2 text-sm text-gray-500">
              Ordering is closed. The menu was locked at {data.menu.cutoffTime}.
            </p>
          )}

          {data.menu.status === 'open' && (
            <>
              <div className="mt-4 space-y-3">
                {data.items.map((item) => {
                  const isSelected = !!selectedItems[item.id];
                  const isSoldOut = item.availableCount <= 0;
                  return (
                    <div
                      key={item.id}
                      className={`flex items-center justify-between rounded border p-4 ${
                        isSelected ? 'border-blue-300 bg-blue-50' : ''
                      } ${isSoldOut ? 'opacity-50' : ''}`}
                    >
                      <div className="flex items-center gap-3">
                        <input
                          type="checkbox"
                          checked={isSelected}
                          onChange={() => toggleItem(item.id)}
                          disabled={isSoldOut}
                          className="h-4 w-4"
                          aria-label={`Select ${item.name}`}
                        />
                        <div>
                          <p className="font-medium">{item.name}</p>
                          {item.description && (
                            <p className="text-sm text-gray-500">{item.description}</p>
                          )}
                          <p className="text-sm text-gray-600">
                            {Number(item.price).toLocaleString()} VND
                            {isSoldOut
                              ? ' — Sold out'
                              : ` — ${item.availableCount} left`}
                          </p>
                        </div>
                      </div>
                      {isSelected && (
                        <div className="flex items-center gap-2">
                          <button
                            type="button"
                            onClick={() => setQuantity(item.id, (selectedItems[item.id] ?? 1) - 1)}
                            className="rounded border px-2 py-0.5 text-sm hover:bg-gray-100"
                            aria-label="Decrease quantity"
                          >
                            -
                          </button>
                          <span className="w-8 text-center text-sm">
                            {selectedItems[item.id]}
                          </span>
                          <button
                            type="button"
                            onClick={() => setQuantity(item.id, (selectedItems[item.id] ?? 1) + 1)}
                            disabled={(selectedItems[item.id] ?? 1) >= item.availableCount}
                            className="rounded border px-2 py-0.5 text-sm hover:bg-gray-100 disabled:opacity-50"
                            aria-label="Increase quantity"
                          >
                            +
                          </button>
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>

              {Object.keys(selectedItems).length > 0 && (
                <div className="mt-6 flex items-center justify-between border-t pt-4">
                  <p className="text-lg font-semibold">
                    Total: {calculateTotal().toLocaleString()} VND
                  </p>
                  <button
                    type="button"
                    onClick={placeOrder}
                    disabled={submitting}
                    className="rounded bg-blue-600 px-6 py-2 text-white hover:bg-blue-700 disabled:opacity-50"
                  >
                    {submitting ? 'Placing...' : 'Place Order'}
                  </button>
                </div>
              )}
            </>
          )}
        </div>
      )}

      {data?.menu && user.role !== 'employee' && !data.myOrder && (
        <div className="rounded border bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-lg font-semibold">Menu Items</h2>
          <div className="space-y-2">
            {data.items.map((item) => (
              <div key={item.id} className="flex justify-between rounded border p-3">
                <div>
                  <p className="font-medium">{item.name}</p>
                  {item.description && <p className="text-sm text-gray-500">{item.description}</p>}
                </div>
                <div className="text-right text-sm">
                  <p>{Number(item.price).toLocaleString()} VND</p>
                  <p className="text-gray-500">{item.availableCount} left</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
