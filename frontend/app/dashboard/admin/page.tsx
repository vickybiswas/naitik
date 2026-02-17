'use client';

import { useAuth } from '@/lib/auth/authContext';
import { useData } from '@/lib/contexts/DataContext';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Users, Lock, CheckSquare, BarChart3, AlertCircle } from 'lucide-react';

export default function AdminPage() {
  const { user } = useAuth();
  const data = useData();
  const users = data?.users || [];
  const roles = data?.roles || [];
  const tasks = data?.tasks || [];
  const events = data?.events || [];
  const audit = data?.audit || [];

  // Get user's role and check admin access
  const userRole = user ? roles.find((r) => r.id === user.role_id) : null;
  const isAdmin = userRole?.access_level === 'global';

  if (!isAdmin) {
    return (
      <div className="flex-1 overflow-auto bg-background p-8">
        <div className="flex items-center gap-4 p-6 bg-destructive/10 border border-destructive/30 rounded-lg">
          <AlertCircle className="w-6 h-6 text-destructive" />
          <div>
            <h2 className="font-semibold text-foreground">Access Denied</h2>
            <p className="text-sm text-foreground/70">You do not have permission to access this page.</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-auto bg-background">
      <div className="p-8 space-y-8 max-w-7xl mx-auto">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-foreground">Admin Dashboard</h1>
          <p className="text-foreground/60 mt-2">System overview and management</p>
        </div>

        {/* Key Stats */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-foreground/70 flex items-center gap-2">
                <Users className="w-4 h-4 text-primary" />
                Total Users
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-foreground">{users.length}</div>
              <p className="text-xs text-foreground/60 mt-1">System users</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-foreground/70 flex items-center gap-2">
                <Lock className="w-4 h-4 text-accent" />
                Roles
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-foreground">{roles.length}</div>
              <p className="text-xs text-foreground/60 mt-1">Role definitions</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-foreground/70 flex items-center gap-2">
                <CheckSquare className="w-4 h-4 text-green-500" />
                Tasks
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-foreground">{tasks.length}</div>
              <p className="text-xs text-foreground/60 mt-1">Total tasks</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-foreground/70 flex items-center gap-2">
                <BarChart3 className="w-4 h-4 text-yellow-500" />
                Audit Logs
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-foreground">{audit.length}</div>
              <p className="text-xs text-foreground/60 mt-1">Total entries</p>
            </CardContent>
          </Card>
        </div>

        {/* Users Section */}
        <Card>
          <CardHeader>
            <CardTitle>System Users</CardTitle>
            <CardDescription>All users in the system</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border">
                    <th className="text-left py-2 px-4 font-semibold text-foreground">Name</th>
                    <th className="text-left py-2 px-4 font-semibold text-foreground">Email</th>
                    <th className="text-left py-2 px-4 font-semibold text-foreground">Access Level</th>
                    <th className="text-left py-2 px-4 font-semibold text-foreground">Tasks</th>
                  </tr>
                </thead>
                <tbody>
                  {users.map((u) => {
                    const userTasks = tasks.filter((t) => t.assigned_user_id === u.id).length;
                    const userRole = roles.find((r) => r.id === u.role_id);
                    return (
                      <tr key={u.id} className="border-b border-border hover:bg-background/50 transition">
                        <td className="py-3 px-4 text-foreground font-semibold">{u.name}</td>
                        <td className="py-3 px-4 text-foreground/70">{u.email}</td>
                        <td className="py-3 px-4">
                          <span className="px-3 py-1 text-xs font-medium bg-primary/20 text-primary rounded-full capitalize">
                            {userRole?.access_level || 'Unknown'}
                          </span>
                        </td>
                        <td className="py-3 px-4 text-foreground/70 font-semibold">{userTasks}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>

        {/* Roles Section */}
        <Card>
          <CardHeader>
            <CardTitle>Role Definitions</CardTitle>
            <CardDescription>System roles and permissions</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {roles.map((role) => (
                <div key={role.id} className="p-4 border border-border rounded-lg">
                  <div className="flex items-start justify-between mb-3">
                    <div>
                      <p className="font-semibold text-foreground">{role.name}</p>
                      <p className="text-xs text-foreground/60 mt-1 capitalize">{role.access_level} access</p>
                    </div>
                  </div>
                  <div className="space-y-2 pt-3 border-t border-border">
                    <p className="text-xs text-foreground/60">Permissions:</p>
                    <div className="flex flex-wrap gap-1">
                      {role.permissions.slice(0, 3).map((permId) => (
                        <span key={permId} className="px-2 py-1 text-xs bg-primary/10 text-primary rounded">
                          {permId}
                        </span>
                      ))}
                      {role.permissions.length > 3 && (
                        <span className="px-2 py-1 text-xs text-foreground/60">+{role.permissions.length - 3} more</span>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>


      </div>
    </div>
  );
}
