'use client';

import { useMemo } from 'react';
import { useAuth } from '@/lib/auth/authContext';
import { useData } from '@/lib/contexts/DataContext';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { BarChart3, CheckCircle2, Clock, AlertCircle } from 'lucide-react';

export default function DashboardPage() {
  const { user } = useAuth();
  const data = useData();
  const tasks = data?.tasks || [];
  const events = data?.events || [];

  // Calculate stats for current user
  const stats = useMemo(() => {
    if (!user) return { total: 0, inProgress: 0, completed: 0, pending: 0 };

    const userTasks = tasks.filter((t) => t.assigned_user_id === user.id);
    return {
      total: userTasks.length,
      inProgress: userTasks.filter((t) => t.status === 'in-progress').length,
      completed: userTasks.filter((t) => t.status === 'completed').length,
      pending: userTasks.filter((t) => t.status === 'pending').length,
    };
  }, [user, tasks]);

  // Recent tasks
  const recentTasks = useMemo(() => {
    if (!user) return [];
    return tasks
      .filter((t) => t.assigned_user_id === user.id)
      .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
      .slice(0, 5);
  }, [user, tasks]);

  // Active events
  const activeEvents = useMemo(() => {
    return events.filter((e) => e.status !== 'completed').slice(0, 5);
  }, [events]);

  return (
    <div className="flex-1 overflow-auto bg-background">
      <div className="p-8 space-y-8 max-w-7xl mx-auto">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-foreground">Welcome, {user?.name}!</h1>
          <p className="text-foreground/60 mt-2">Here's an overview of your tasks and events.</p>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-foreground/70">Total Tasks</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-foreground">{stats.total}</div>
              <p className="text-xs text-foreground/60 mt-1">Assigned to you</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-foreground/70 flex items-center gap-2">
                <Clock className="w-4 h-4 text-accent" />
                In Progress
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-accent">{stats.inProgress}</div>
              <p className="text-xs text-foreground/60 mt-1">Currently working on</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-foreground/70 flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-green-500" />
                Completed
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-green-500">{stats.completed}</div>
              <p className="text-xs text-foreground/60 mt-1">Finished tasks</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-foreground/70 flex items-center gap-2">
                <AlertCircle className="w-4 h-4 text-yellow-500" />
                Pending
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-yellow-500">{stats.pending}</div>
              <p className="text-xs text-foreground/60 mt-1">Not started</p>
            </CardContent>
          </Card>
        </div>

        {/* Active Events */}
        <Card>
          <CardHeader>
            <CardTitle>Active Events</CardTitle>
            <CardDescription>Events currently in progress</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {activeEvents.length === 0 ? (
                <p className="text-foreground/60 text-sm">No active events</p>
              ) : (
                activeEvents.map((event) => (
                  <div
                    key={event.id}
                    className="flex items-center justify-between p-4 border border-border rounded-lg hover:bg-card/50 transition"
                  >
                    <div>
                      <p className="font-semibold text-foreground">{event.name}</p>
                      <p className="text-sm text-foreground/60 line-clamp-1">{event.description || 'No description'}</p>
                    </div>
                    <span className="px-3 py-1 text-xs font-medium bg-primary/20 text-primary rounded-full capitalize">
                      {event.status}
                    </span>
                  </div>
                ))
              )}
            </div>
          </CardContent>
        </Card>

        {/* Recent Tasks */}
        <Card>
          <CardHeader>
            <CardTitle>Recent Tasks</CardTitle>
            <CardDescription>Your latest assigned tasks</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {recentTasks.length === 0 ? (
                <p className="text-foreground/60 text-sm">No tasks assigned yet</p>
              ) : (
                recentTasks.map((task) => (
                  <div
                    key={task.id}
                    className="flex items-center justify-between p-4 border border-border rounded-lg hover:bg-card/50 transition"
                  >
                    <div>
                      <p className="font-semibold text-foreground">{task.name}</p>
                      <p className="text-sm text-foreground/60">{task.remarks}</p>
                    </div>
                    <span
                      className={`px-3 py-1 text-xs font-medium rounded-full ${
                        task.status === 'completed'
                          ? 'bg-green-500/20 text-green-700 dark:text-green-400'
                          : task.status === 'in-progress'
                          ? 'bg-accent/20 text-accent'
                          : 'bg-yellow-500/20 text-yellow-700 dark:text-yellow-400'
                      }`}
                    >
                      {task.status}
                    </span>
                  </div>
                ))
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
