'use client';

import { useState, useMemo } from 'react';
import type { Task, Notification, Audit } from '@/lib/types/generated';
import { useAuth } from '@/lib/auth/authContext';
import { useData } from '@/lib/contexts/DataContext';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogFooter,
} from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { AlertCircle, CheckCircle2 } from 'lucide-react';

interface TaskDialogProps {
  task: Task;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onTaskUpdated: () => void;
}

type TaskStatus = 'pending' | 'in-progress' | 'on-hold' | 'completed' | 'cancelled';
const TASK_STATUSES: TaskStatus[] = ['pending', 'in-progress', 'on-hold', 'completed', 'cancelled'];

export function TaskDialog({ task, open, onOpenChange, onTaskUpdated }: TaskDialogProps) {
  const { user } = useAuth();
  const data = useData();
  const users = data?.users || [];
  const tasks = data?.tasks || [];
  const audits = data?.audit || [];
  const updateTask = data?.updateTask;
  const addAuditEntry = data?.addAuditEntry;

  const [remarks, setRemarks] = useState(task.remarks || '');
  const [newStatus, setNewStatus] = useState<TaskStatus>(task.status);
  const [isSaving, setIsSaving] = useState(false);

  // Find dependencies
  const dependencies = useMemo(() => {
    return tasks.filter((t) => task.dependencies?.includes(t.id) || []);
  }, [task.dependencies, tasks]);

  const areDependenciesComplete = useMemo(() => {
    return dependencies.every((dep) => dep.status === 'completed');
  }, [dependencies]);

  // Find audit trail entries for this task
  const auditTrail = useMemo<Audit[]>(() => {
    return audits.filter(a => a.task_id === task.id);
  }, [audits, task.id]);

  const assignedUser = useMemo(() => users.find((u) => u.id === task.assigned_user_id), [task.assigned_user_id, users]);

  const canChangeStatus = areDependenciesComplete || task.status === 'on-hold' || task.status === 'in-progress' || task.status === 'completed';

  const handleStatusChange = async () => {
    if (newStatus === task.status && remarks === task.remarks) {
      onOpenChange(false);
      return;
    }

    if (!canChangeStatus && newStatus !== task.status) {
      alert('Cannot change status - dependencies are not complete');
      return;
    }

    setIsSaving(true);
    setTimeout(() => {
      updateTask(task.id, { status: newStatus as TaskStatus, remarks });
      if (user && (newStatus !== task.status || remarks !== task.remarks) && addAuditEntry) {
        addAuditEntry({
          task_id: task.id,
          action: 'comment_added',
          user_id: user.id,
          remarks: remarks || undefined,
        });
      }
      setIsSaving(false);
      onTaskUpdated();
    }, 300);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>{task.name}</DialogTitle>
          <DialogDescription>{task.description}</DialogDescription>
        </DialogHeader>

        <div className="space-y-6 py-4">
          {/* Task Information */}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm font-semibold text-foreground/70">Status</p>
              <p className="text-sm text-foreground mt-1 capitalize">{task.status}</p>
            </div>
            <div>
              <p className="text-sm font-semibold text-foreground/70">Priority</p>
              <p className="text-sm text-foreground mt-1 capitalize">{task.priority || 'Not set'}</p>
            </div>
            <div>
              <p className="text-sm font-semibold text-foreground/70">Assigned To</p>
              <p className="text-sm text-foreground mt-1">{assignedUser?.name}</p>
            </div>
            <div>
              <p className="text-sm font-semibold text-foreground/70">Role</p>
              <p className="text-sm text-foreground mt-1">{task.role_id}</p>
            </div>
          </div>

          {/* Dependencies */}
          {dependencies.length > 0 && (
            <div className="space-y-2">
              <p className="text-sm font-semibold text-foreground/70">Dependencies</p>
              <div className="space-y-2">
                {dependencies.map((dep) => (
                  <div key={dep.id} className="p-3 bg-background border border-border rounded-lg flex items-start gap-3">
                    <div className="flex-1">
                      <p className="text-sm font-semibold text-foreground">{dep.name}</p>
                      <p className={`text-xs mt-1 font-semibold capitalize ${dep.status === 'completed'
                          ? 'text-green-600 dark:text-green-400'
                          : 'text-amber-600 dark:text-amber-400'
                        }`}>
                        {dep.status}
                      </p>
                    </div>
                    {dep.status === 'completed' ? (
                      <CheckCircle2 className="w-4 h-4 text-green-600 dark:text-green-400 mt-1 flex-shrink-0" />
                    ) : (
                      <AlertCircle className="w-4 h-4 text-amber-600 dark:text-amber-400 mt-1 flex-shrink-0" />
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Status Change */}
          <div className="space-y-3 p-4 bg-background border border-border rounded-lg">
            <p className="text-sm font-semibold text-foreground">Update Status</p>
            <select
              value={newStatus}
              onChange={(e) => setNewStatus(e.target.value as TaskStatus)}
              disabled={isSaving}
              className="w-full px-3 py-2 rounded-lg border border-border bg-background text-foreground hover:border-primary/50 transition disabled:opacity-50"
            >
              {TASK_STATUSES.map((status) => (
                <option key={status} value={status}>
                  {status.charAt(0).toUpperCase() + status.slice(1).replace('-', ' ')}
                </option>
              ))}
            </select>

            {!areDependenciesComplete && dependencies.length > 0 && (
              <div className="flex items-start gap-2 p-3 bg-amber-50 dark:bg-amber-950 rounded-lg border border-amber-200 dark:border-amber-800">
                <AlertCircle className="w-4 h-4 text-amber-600 dark:text-amber-400 flex-shrink-0 mt-0.5" />
                <p className="text-xs text-amber-600 dark:text-amber-400">
                  This task has incomplete dependencies. Complete them first to change status.
                </p>
              </div>
            )}
          </div>

          {/* Remarks */}
          <div className="space-y-2">
            <label className="text-sm font-semibold text-foreground">Add Remarks</label>
            <Textarea
              value={remarks}
              onChange={(e) => setRemarks(e.target.value)}
              placeholder="Add status update or notes..."
              disabled={isSaving}
              className="min-h-24 resize-none"
            />
          </div>

          {/* Audit Trail */}
          {auditTrail.length > 0 && (
            <div className="space-y-3">
              <p className="text-sm font-semibold text-foreground">Activity</p>
              <div className="space-y-2 max-h-48 overflow-y-auto">
                {auditTrail
                  .sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime())
                  .slice(0, 5)
                  .map((entry) => (
                    <div key={entry.id} className="p-2 bg-background border border-border rounded text-xs">
                      <p className="font-semibold text-foreground capitalize">{entry.action.replace('_', ' ')}</p>
                      <p className="text-foreground/60">{new Date(entry.timestamp).toLocaleString()}</p>
                      {entry.remarks && <p className="text-foreground/70 mt-1">{entry.remarks}</p>}
                    </div>
                  ))}
              </div>
            </div>
          )}
        </div>

        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)} disabled={isSaving}>
            Cancel
          </Button>
          <Button
            onClick={handleStatusChange}
            disabled={isSaving || (newStatus === task.status && remarks === task.remarks)}
            className="bg-primary text-primary-foreground hover:bg-primary/90"
          >
            {isSaving ? 'Saving...' : 'Update Task'}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
