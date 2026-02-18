'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useAuth } from '@/lib/auth/authContext';
import { useData } from '@/lib/contexts/DataContext';
import { useMemo } from 'react';
import { LayoutGrid, KanbanSquare, Settings, Users, BarChart3, Archive } from 'lucide-react';
import { cn } from '@/lib/utils';

export function DashboardSidebar() {
  const pathname = usePathname();
  const { user } = useAuth();
  const data = useData();
  const roles = data?.roles || [];

  const userRole = useMemo(() => {
    console.log('DEBUG SIDEBAR - user.role_id:', user?.role_id);
    console.log('DEBUG SIDEBAR - roles list:', roles);
    const found = user && roles ? roles.find(r => String(r.id) === String(user.role_id)) : null;
    console.log('DEBUG SIDEBAR - found role:', found);
    return found;
  }, [user, roles]);

  const isAdmin = userRole?.access_level === 'global';

  const mainNavItems = [
    { href: '/dashboard', label: 'Overview', icon: LayoutGrid },
    { href: '/dashboard/users', label: 'Users', icon: Users },
    { href: '/dashboard/board', label: 'Kanban Board', icon: KanbanSquare },
    { href: '/dashboard/events', label: 'Events', icon: Archive },
    { href: '/dashboard/settings', label: 'Settings', icon: Settings },
  ];

  const adminNavItems = [
    { href: '/dashboard/admin', label: 'Admin Dashboard', icon: Settings },
    { href: '/dashboard/admin/workflows', label: 'Workflow Builder', icon: LayoutGrid },
    { href: '/dashboard/admin/audit', label: 'Audit Trail', icon: BarChart3 },
  ];

  return (
    <aside className="w-64 border-r border-border bg-sidebar hidden md:flex flex-col">
      <div className="flex-1 overflow-auto py-6 px-4">
        <div className="space-y-8">
          {/* Main Navigation */}
          <nav className="space-y-2">
            <p className="text-xs font-semibold text-sidebar-foreground/60 uppercase px-3 mb-4">Menu</p>
            {mainNavItems.map((item) => {
              const Icon = item.icon;
              const isActive = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    'flex items-center gap-3 px-3 py-2 rounded-lg transition text-sm font-medium',
                    isActive
                      ? 'bg-sidebar-primary text-sidebar-primary-foreground'
                      : 'text-sidebar-foreground/70 hover:bg-sidebar-accent hover:text-sidebar-foreground'
                  )}
                >
                  <Icon className="w-4 h-4" />
                  {item.label}
                </Link>
              );
            })}
          </nav>

          {/* Admin Navigation - Only visible to admins */}
          {isAdmin && (
            <nav className="space-y-2">
              <p className="text-xs font-semibold text-sidebar-foreground/60 uppercase px-3 mb-4">Administration</p>
              {adminNavItems.map((item) => {
                const Icon = item.icon;
                const isActive = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={cn(
                      'flex items-center gap-3 px-3 py-2 rounded-lg transition text-sm font-medium',
                      isActive
                        ? 'bg-sidebar-primary text-sidebar-primary-foreground'
                        : 'text-sidebar-foreground/70 hover:bg-sidebar-accent hover:text-sidebar-foreground'
                    )}
                  >
                    <Icon className="w-4 h-4" />
                    {item.label}
                  </Link>
                );
              })}
            </nav>
          )}
        </div>
      </div>

      {/* Footer */}
      <div className="border-t border-sidebar-border p-4">
        <p className="text-xs text-sidebar-foreground/60">
          Role: <span className="font-semibold text-sidebar-foreground">{userRole?.name}</span>
        </p>
      </div>
    </aside>
  );
}
