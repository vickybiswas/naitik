'use client';

import type { Task } from '@/lib/types/generated';
import { useData } from '@/lib/contexts/DataContext';
import { useMemo } from 'react';
import { ChevronRight, AlertCircle, CheckCircle2 } from 'lucide-react';

interface TaskCardProps {
  task: Task;
  onClick: () => void;
}

export function TaskCard({ task, onClick }: TaskCardProps) {
  const data = useData();
  const users = data?.users || [];
  const tasks = data?.tasks || [];

  const user = useMemo(() =>
    users.find((u) => u.id === task.assigned_user_id)
  , [users, task.assigned_user_id]);

  const areDependenciesComplete = useMemo(() => {
    if (!task.dependencies || task.dependencies.length === 0) return true;
    return task.dependencies.every(depId => 
      tasks.find(t => t.id === depId)?.status === 'completed'
    );
  }, [task.dependencies, tasks]);

  const getPriorityColor = (priority?: string) => {
    switch (priority) {
      case 'critical':
        return 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200';
      case 'high':
        return 'bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-200';
      case 'medium':
        return 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200';
      case 'low':
        return 'bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-200';
      default:
        return 'bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-200';
    }
  };

  return (
    <button
      onClick={onClick}
      className="w-full p-4 bg-background border border-border rounded-lg hover:border-primary/50 hover:shadow-md transition text-left group"
    >
      <div className="space-y-3">
        {/* Title */}
        <div className="flex items-start justify-between gap-2">
          <h3 className="font-semibold text-sm text-foreground group-hover:text-primary transition line-clamp-2">
            {task.name}
          </h3>
          <ChevronRight className="w-4 h-4 text-foreground/40 flex-shrink-0 group-hover:text-primary/50" />
        </div>

        {/* Description */}
        {task.description && (
          <p className="text-xs text-foreground/60 line-clamp-2">{task.description}</p>
        )}

        {/* Priority & Dependencies */}
        <div className="flex items-center gap-2 flex-wrap">
          {task.priority && (
            <span className={`text-xs font-semibold px-2 py-1 rounded capitalize ${getPriorityColor(task.priority)}`}>
              {task.priority}
            </span>
          )}

          {task.dependencies && task.dependencies.length > 0 && !areDependenciesComplete && (
            <span className="text-xs flex items-center gap-1 text-amber-600 dark:text-amber-400">
              <AlertCircle className="w-3 h-3" />
              Blocked
            </span>
          )}

          {task.status === 'completed' && (
            <span className="text-xs flex items-center gap-1 text-green-600 dark:text-green-400">
              <CheckCircle2 className="w-3 h-3" />
              Done
            </span>
          )}
        </div>

        {/* Assigned User */}
        {user && (
          <div className="pt-2 border-t border-border">
            <p className="text-xs text-foreground/60">
              {user.name}
            </p>
          </div>
        )}
      </div>
    </button>
  );
}
