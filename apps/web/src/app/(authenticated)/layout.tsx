'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { AuthGuard } from '@/components/auth/AuthGuard';
import { useAuth, useLogout } from '@/lib/hooks/useAuth';

const ROLE_BADGE: Record<string, { label: string; className: string }> = {
  admin: { label: 'Admin', className: 'bg-blue-100 text-blue-700' },
  employee: { label: 'Employee', className: 'bg-green-100 text-green-700' },
  kitchen: { label: 'Kitchen', className: 'bg-orange-100 text-orange-700' },
};

const NAV_LINKS: Record<string, { href: string; label: string }[]> = {
  employee: [
    { href: '/dashboard', label: 'Dashboard' },
    { href: '/my-orders', label: 'My Orders' },
  ],
  kitchen: [
    { href: '/kitchen', label: 'Kitchen List' },
  ],
  admin: [
    { href: '/admin/menus', label: 'Menus' },
    { href: '/admin/reports', label: 'Reports' },
  ],
};

function Navbar() {
  const { user } = useAuth();
  const logout = useLogout();
  const pathname = usePathname();

  const links = user ? NAV_LINKS[user.role] ?? [] : [];
  const badge = user ? ROLE_BADGE[user.role] : null;

  return (
    <nav className="border-b bg-white">
      <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
        <div className="flex items-center gap-6">
          <Link href="/dashboard" className="text-lg font-semibold">
            Meal Order
          </Link>
          <div className="flex items-center gap-1">
            {links.map((link) => (
              <Link
                key={link.href}
                href={link.href as never}
                className={`rounded px-3 py-1.5 text-sm ${
                  pathname === link.href || pathname.startsWith(link.href + '/')
                    ? 'bg-gray-100 font-medium text-gray-900'
                    : 'text-gray-600 hover:bg-gray-50'
                }`}
              >
                {link.label}
              </Link>
            ))}
          </div>
        </div>
        <div className="flex items-center gap-4">
          {user && (
            <span className="text-sm text-gray-600">
              {user.email}
              {badge && (
                <span className={`ml-2 rounded px-2 py-0.5 text-xs ${badge.className}`}>
                  {badge.label}
                </span>
              )}
            </span>
          )}
          <button
            type="button"
            onClick={logout}
            className="rounded border border-gray-300 px-3 py-1 text-sm hover:bg-gray-50"
          >
            Logout
          </button>
        </div>
      </div>
    </nav>
  );
}

export default function AuthenticatedLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <AuthGuard>
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="mx-auto max-w-5xl px-4 py-8">{children}</div>
      </div>
    </AuthGuard>
  );
}
