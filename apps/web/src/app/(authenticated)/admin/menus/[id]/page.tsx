'use client';

import { useCallback, useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { apiFetch, ApiClientError } from '@/lib/api/client';
import { FormInput } from '@/components/ui/FormInput';
import type { Menu, MenuDetailResponse, MenuItem } from '@/types/menu';

export default function MenuDetailPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [data, setData] = useState<MenuDetailResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionLoading, setActionLoading] = useState(false);

  // Add item form
  const [showAddForm, setShowAddForm] = useState(false);
  const [newItem, setNewItem] = useState({
    name: '',
    description: '',
    price: '',
    availableCount: '',
  });

  const fetchMenu = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await apiFetch<MenuDetailResponse>(`/api/v1/menus/${id}`);
      setData(result);
    } catch (e) {
      setError(e instanceof ApiClientError ? e.message : 'Failed to load menu');
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => { fetchMenu(); }, [fetchMenu]);

  const lockMenu = async () => {
    setActionLoading(true);
    setError(null);
    try {
      await apiFetch<Menu>(`/api/v1/menus/${id}/lock`, { method: 'POST' });
      await fetchMenu();
    } catch (e) {
      setError(e instanceof ApiClientError ? e.message : 'Failed to lock menu');
    } finally {
      setActionLoading(false);
    }
  };

  const addItem = async (e: React.FormEvent) => {
    e.preventDefault();
    setActionLoading(true);
    setError(null);
    try {
      await apiFetch<MenuItem>(`/api/v1/menus/${id}/items`, {
        method: 'POST',
        body: {
          name: newItem.name,
          description: newItem.description || undefined,
          price: Number(newItem.price),
          availableCount: Number(newItem.availableCount),
        },
      });
      setNewItem({ name: '', description: '', price: '', availableCount: '' });
      setShowAddForm(false);
      await fetchMenu();
    } catch (e) {
      setError(e instanceof ApiClientError ? e.message : 'Failed to add item');
    } finally {
      setActionLoading(false);
    }
  };

  const deleteItem = async (itemId: string) => {
    setActionLoading(true);
    setError(null);
    try {
      await apiFetch<undefined>(`/api/v1/menus/${id}/items/${itemId}`, {
        method: 'DELETE',
      });
      await fetchMenu();
    } catch (e) {
      setError(e instanceof ApiClientError ? e.message : 'Failed to delete item');
    } finally {
      setActionLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-4" role="status" aria-busy="true">
        <div className="h-8 w-48 animate-pulse rounded bg-gray-200" />
        <div className="h-64 animate-pulse rounded bg-gray-200" />
      </div>
    );
  }

  if (!data) {
    return (
      <div className="rounded border bg-white p-8 text-center text-gray-500">
        Menu not found.
        <button type="button" onClick={() => router.push('/admin/menus')} className="ml-2 text-blue-600 underline">
          Back to list
        </button>
      </div>
    );
  }

  const isLocked = data.menu.status === 'locked';

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Menu: {data.menu.date}</h1>
          <p className="mt-1 text-gray-600">
            Cutoff: {data.menu.cutoffTime}
            <span className={`ml-3 rounded px-2 py-0.5 text-xs ${
              isLocked ? 'bg-gray-100 text-gray-600' : 'bg-green-100 text-green-700'
            }`}>
              {data.menu.status}
            </span>
          </p>
        </div>
        {!isLocked && (
          <button
            type="button"
            onClick={lockMenu}
            disabled={actionLoading}
            className="rounded border border-red-300 px-4 py-2 text-sm text-red-600 hover:bg-red-50 disabled:opacity-50"
          >
            Lock Menu
          </button>
        )}
      </div>

      {error && (
        <div className="rounded border border-red-200 bg-red-50 p-4 text-sm text-red-700" role="alert">
          {error}
        </div>
      )}

      <div className="rounded border bg-white shadow-sm">
        <div className="flex items-center justify-between border-b px-4 py-3">
          <h2 className="font-semibold">Items ({data.items.length})</h2>
          {!isLocked && (
            <button
              type="button"
              onClick={() => setShowAddForm(!showAddForm)}
              className="text-sm text-blue-600 hover:underline"
            >
              {showAddForm ? 'Cancel' : '+ Add Item'}
            </button>
          )}
        </div>

        {showAddForm && !isLocked && (
          <form onSubmit={addItem} className="space-y-3 border-b bg-gray-50 p-4">
            <div className="grid grid-cols-2 gap-3">
              <FormInput
                label="Name"
                name="itemName"
                value={newItem.name}
                onChange={(e) => setNewItem({ ...newItem, name: e.target.value })}
                required
              />
              <FormInput
                label="Price"
                name="price"
                type="number"
                min="1"
                step="1000"
                value={newItem.price}
                onChange={(e) => setNewItem({ ...newItem, price: e.target.value })}
                required
              />
              <FormInput
                label="Available Count"
                name="availableCount"
                type="number"
                min="1"
                value={newItem.availableCount}
                onChange={(e) => setNewItem({ ...newItem, availableCount: e.target.value })}
                required
              />
              <FormInput
                label="Description (optional)"
                name="description"
                value={newItem.description}
                onChange={(e) => setNewItem({ ...newItem, description: e.target.value })}
              />
            </div>
            <button
              type="submit"
              disabled={actionLoading}
              className="rounded bg-blue-600 px-4 py-1.5 text-sm text-white hover:bg-blue-700 disabled:opacity-50"
            >
              {actionLoading ? 'Adding...' : 'Add Item'}
            </button>
          </form>
        )}

        {data.items.length === 0 ? (
          <div className="p-8 text-center text-gray-500">
            No items yet. Add your first item.
          </div>
        ) : (
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b bg-gray-50 text-left text-gray-500">
                <th className="px-4 py-3">Name</th>
                <th className="px-4 py-3">Description</th>
                <th className="px-4 py-3 text-right">Price</th>
                <th className="px-4 py-3 text-right">Available</th>
                {!isLocked && <th className="px-4 py-3 text-right">Actions</th>}
              </tr>
            </thead>
            <tbody>
              {data.items.map((item) => (
                <tr key={item.id} className="border-b">
                  <td className="px-4 py-3 font-medium">{item.name}</td>
                  <td className="px-4 py-3 text-gray-500">{item.description || '—'}</td>
                  <td className="px-4 py-3 text-right">{Number(item.price).toLocaleString()}</td>
                  <td className="px-4 py-3 text-right">{item.availableCount}</td>
                  {!isLocked && (
                    <td className="px-4 py-3 text-right">
                      <button
                        type="button"
                        onClick={() => deleteItem(item.id)}
                        disabled={actionLoading}
                        className="text-red-600 hover:underline disabled:opacity-50"
                      >
                        Delete
                      </button>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
