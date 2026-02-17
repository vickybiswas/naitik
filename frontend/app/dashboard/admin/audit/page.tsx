'use client';

import { useMemo, useState } from 'react';
import { useAuth } from '@/lib/auth/authContext';
import { useData } from '@/lib/contexts/DataContext';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Search, Clock, AlertCircle } from 'lucide-react';

export default function AuditTrailPage() {
  const { user } = useAuth();
  const data = useData();
  const audits = data?.audit || [];
  const users = data?.users || [];
  const tasks = data?.tasks || [];
  const roles = data?.roles || [];
  const [searchTerm, setSearchTerm] = useState('');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');

  // Filter and sort audits (must be before conditional return)
  const filteredAudits = useMemo(() => {
    let result = audits.filter((audit) =>
      audit.id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      audit.action.toLowerCase().includes(searchTerm.toLowerCase()) ||
      (audit.remarks?.toLowerCase() || '').includes(searchTerm.toLowerCase())
    );

    return result.sort((a, b) => {
      const timeA = new Date(a.timestamp).getTime();
      const timeB = new Date(b.timestamp).getTime();
      return sortOrder === 'desc' ? timeB - timeA : timeA - timeB;
    });
  }, [audits, searchTerm, sortOrder]);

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
          <h1 className="text-3xl font-bold text-foreground">Audit Trail</h1>
          <p className="text-foreground/60 mt-2">Complete activity log and system events</p>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-foreground/70">Total Events</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-foreground">{audits.length}</div>
              <p className="text-xs text-foreground/60 mt-1">Logged activities</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-foreground/70">Active Users</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-foreground">{new Set(audits.map((a) => a.user_id)).size}</div>
              <p className="text-xs text-foreground/60 mt-1">Unique users</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-foreground/70">Action Types</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-foreground">{new Set(audits.map((a) => a.action)).size}</div>
              <p className="text-xs text-foreground/60 mt-1">Unique actions</p>
            </CardContent>
          </Card>
        </div>

        {/* Audit Trail Table */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between flex-wrap gap-4">
              <div>
                <CardTitle>Activity Log</CardTitle>
                <CardDescription>Immutable record of all system activities</CardDescription>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => setSortOrder(sortOrder === 'desc' ? 'asc' : 'desc')}
                  className="px-3 py-2 text-xs font-medium border border-border rounded-lg hover:bg-muted/50 transition"
                >
                  {sortOrder === 'desc' ? 'Newest First' : 'Oldest First'}
                </button>
              </div>
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            {/* Search Box */}
            <div className="relative">
              <Search className="absolute left-3 top-3 w-4 h-4 text-foreground/40" />
              <input
                type="text"
                placeholder="Search by ID, action, or remarks..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 rounded-lg border border-border bg-background text-foreground placeholder:text-foreground/40"
              />
            </div>

            {/* Audit Entries */}
            <div className="space-y-3 max-h-96 overflow-y-auto">
              {filteredAudits.length === 0 ? (
                <div className="text-center py-8">
                  <p className="text-foreground/60">No audit entries found</p>
                </div>
              ) : (
                filteredAudits.map((audit) => {
                  const auditUser = users.find((u) => u.id === audit.user_id);
                  const task = tasks.find((t) => t.id === audit.task_id);

                  return (
                    <div
                      key={audit.id}
                      className="p-4 border border-border rounded-lg hover:bg-muted/30 transition space-y-2"
                    >
                      <div className="flex items-start justify-between gap-4">
                        <div className="flex-1 space-y-2">
                          <div className="flex items-center gap-2 flex-wrap">
                            <Badge variant="outline" className="text-xs">
                              {audit.id}
                            </Badge>
                            <Badge
                              className={`text-xs capitalize ${
                                audit.action.includes('update')
                                  ? 'bg-blue-500/20 text-blue-700 dark:text-blue-400'
                                  : audit.action.includes('create')
                                  ? 'bg-green-500/20 text-green-700 dark:text-green-400'
                                  : audit.action.includes('delete')
                                  ? 'bg-red-500/20 text-red-700 dark:text-red-400'
                                  : 'bg-primary/20 text-primary'
                              }`}
                            >
                              {audit.action}
                            </Badge>
                          </div>

                          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                            <div>
                              <p className="text-foreground/60 text-xs">User</p>
                              <p className="font-semibold text-foreground">{auditUser?.name || 'Unknown'}</p>
                            </div>
                            <div>
                              <p className="text-foreground/60 text-xs">Task</p>
                              <p className="font-semibold text-foreground">{task?.name || audit.task_id}</p>
                            </div>
                            <div>
                              <p className="text-foreground/60 text-xs">Timestamp</p>
                              <p className="font-semibold text-foreground">
                                {new Date(audit.timestamp).toLocaleString()}
                              </p>
                            </div>
                          </div>

                          <div>
                            <p className="text-foreground/60 text-xs">Remarks</p>
                            <p className="text-foreground text-sm">{audit.remarks}</p>
                          </div>
                        </div>
                        <Clock className="w-4 h-4 text-foreground/40 flex-shrink-0 mt-1" />
                      </div>
                    </div>
                  );
                })
              )}
            </div>

            {/* Footer */}
            <div className="text-xs text-foreground/60 pt-4 border-t border-border">
              Showing {filteredAudits.length} of {audits.length} entries
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
