'use client';

import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { useAuth } from '@/lib/auth/authContext';
import { useData } from '@/lib/contexts/DataContext';
import { useMemo } from 'react';
import { Calendar, LogOut, Bell, Settings } from 'lucide-react';

export function DashboardNav() {
  const router = useRouter();
  const { user, logout } = useAuth();
  const data = useData();
  const notifications = data?.notifications || [];

  const unreadNotifications = useMemo(() =>
    user ? notifications.filter(n => !n.read && n.user_id === user.id) : []
    , [user, notifications]);

  const handleLogout = () => {
    logout();
    router.push('/login');
  };

  return (
    <nav className="h-16 border-b border-border bg-card px-6 flex items-center justify-between">
      <Link href="/dashboard" className="flex items-center gap-2">
        <Calendar className="w-5 h-5 text-primary" />
        <span className="text-lg font-bold text-foreground">Naitik</span>
      </Link>

      <div className="flex items-center gap-4">
        <div className="relative">
          <button className="p-2 hover:bg-background rounded-lg transition relative">
            <Bell className="w-5 h-5 text-foreground/70" />
            {unreadNotifications.length > 0 && (
              <span className="absolute top-1 right-1 w-2 h-2 bg-destructive rounded-full" />
            )}
          </button>
        </div>

        <Link href="/dashboard/settings">
          <Button variant="ghost" size="icon" className="text-foreground/70 hover:text-foreground">
            <Settings className="w-5 h-5" />
          </Button>
        </Link>

        <div className="flex items-center gap-3 pl-4 border-l border-border">
          <div className="text-right">
            <p className="font-semibold text-sm text-foreground">{user?.name}</p>
            <p className="text-xs text-foreground/60">{user?.email}</p>
          </div>
          <Button
            variant="ghost"
            size="sm"
            onClick={handleLogout}
            className="text-foreground/70 hover:text-foreground hover:bg-background"
          >
            <LogOut className="w-4 h-4" />
          </Button>
        </div>
      </div>
    </nav>
  );
}
