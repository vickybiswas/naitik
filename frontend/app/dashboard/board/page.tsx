'use client';

import { useState, useMemo } from 'react';
import { useData } from '@/lib/contexts/DataContext';
import { useAuth } from '@/lib/auth/authContext';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { CheckCircle2 } from 'lucide-react';

const statusOrder = ['pending', 'in-progress', 'on-hold', 'completed'];
const statusColors = {
  pending: 'bg-yellow-500/20 text-yellow-700 dark:text-yellow-400',
  'in-progress': 'bg-blue-500/20 text-blue-700 dark:text-blue-400',
  'on-hold': 'bg-amber-500/20 text-amber-700 dark:text-amber-400',
  completed: 'bg-green-500/20 text-green-700 dark:text-green-400',
};

export default function KanbanBoardPage() {
  const { user } = useAuth();
  const data = useData();
  const tasks = data?.tasks || [];
  const events = data?.events || [];
  const updateTask = data?.updateTask;
  const addAuditEntry = data?.addAuditEntry;
  const [selectedTask, setSelectedTask] = useState<string | null>(null);
  const [selectedEventId, setSelectedEventId] = useState<string>('');
  const [remarks, setRemarks] = useState('');
  const [isSaving, setIsSaving] = useState(false);

  // Get active events
  const activeEvents = useMemo(() => {
    return events.filter((e) => e.status !== 'completed');
  }, [events]);

  // Set default event on load
  useMemo(() => {
    if (!selectedEventId && activeEvents.length > 0) {
      setSelectedEventId(activeEvents[0].id);
    }
  }, [activeEvents, selectedEventId]);

  // Filter tasks by selected event
  const eventTasks = useMemo(() => {
    return tasks.filter((t) => t.event_id === selectedEventId);
  }, [tasks, selectedEventId]);

  // Group tasks by status
  const tasksByStatus = useMemo(() => {
    return statusOrder.reduce(
      (acc, status) => {
        acc[status] = eventTasks.filter((t) => t.status === status);
        return acc;
      },
      {} as Record<string, typeof eventTasks>
    );
  }, [eventTasks]);

  const selectedTaskData = tasks.find((t) => t.id === selectedTask);

  const handleStatusChange = (newStatus: string) => {
    if (selectedTask && updateTask && user && addAuditEntry) {
      const task = tasks.find((t) => t.id === selectedTask);
      
      // Add audit entry
      addAuditEntry({
        task_id: selectedTask,
        action: 'status_changed',
        user_id: user.id,
        old_value: task?.status,
        new_value: newStatus,
        remarks: remarks || `Status changed from ${task?.status} to ${newStatus}`,
      });
      
      // Update task with new status
      updateTask(selectedTask, {
        status: newStatus as any,
        remarks: remarks || `Status changed to ${newStatus}`,
      });
    }
  };

  const handleSave = async () => {
    if (selectedTask && updateTask && user && remarks.trim() && addAuditEntry) {
      setIsSaving(true);
      try {
        const task = tasks.find((t) => t.id === selectedTask);
        
        // Add audit entry for comment
        addAuditEntry({
          task_id: selectedTask,
          action: 'comment_added',
          user_id: user.id,
          remarks,
        });
        
        // Update task with new remarks
        await updateTask(selectedTask, {
          remarks,
        });
        
        // Close and reset
        setSelectedTask(null);
        setRemarks('');
      } finally {
        setIsSaving(false);
      }
    }
  };

  return (
    <>
      <div className="flex-1 overflow-auto bg-background">
        <div className="p-8 space-y-6">
          {/* Header */}
          <div className="space-y-4">
            <h1 className="text-3xl font-bold text-foreground">Task Kanban Board</h1>
            <div className="flex items-center gap-3">
              <span className="text-sm text-foreground/60">Filter by Event:</span>
              <select
                value={selectedEventId}
                onChange={(e) => setSelectedEventId(e.target.value)}
                className="px-3 py-2 rounded-lg border border-border bg-background text-foreground"
              >
                <option value="">All Events</option>
                {activeEvents.map((event) => (
                  <option key={event.id} value={event.id}>
                    {event.name}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Kanban Board */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 pb-4">
            {statusOrder.map((status) => (
              <div key={status} className="space-y-4">
                <div className="flex items-center justify-between">
                  <h2 className="font-semibold text-foreground capitalize">{status.replace('-', ' ')}</h2>
                  <span className="px-2 py-1 text-xs bg-muted text-foreground/70 rounded">{tasksByStatus[status].length}</span>
                </div>

                <div className="space-y-3 min-h-96 p-4 rounded-lg border-2 bg-muted/30 border-border">
                  {tasksByStatus[status].map((task) => {
                    const event = events.find((e) => e.id === task.event_id);
                    return (
                      <Card
                        key={task.id}
                        onClick={() => setSelectedTask(task.id)}
                        className="cursor-pointer hover:shadow-md transition border-l-4 border-l-primary hover:bg-card/80"
                      >
                        <CardContent className="p-4 space-y-2">
                          <p className="font-semibold text-foreground text-sm line-clamp-2">{task.name}</p>
                          <p className="text-xs text-foreground/60">{event?.name || 'Unknown Event'}</p>
                          <div className="flex items-center justify-between pt-2">
                            <span className={`px-2 py-0.5 text-xs font-medium rounded capitalize ${statusColors[status as keyof typeof statusColors]}`}>
                              {task.status}
                            </span>
                            {task.dependencies && task.dependencies.length > 0 && (
                              <span className="text-xs text-foreground/50">Deps: {task.dependencies.length}</span>
                            )}
                          </div>
                        </CardContent>
                      </Card>
                    );
                  })}
                  {tasksByStatus[status].length === 0 && (
                    <div className="flex items-center justify-center h-32 text-foreground/40">
                      <p className="text-sm">No tasks</p>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

    {/* Task Details Modal */}
    <Dialog open={!!selectedTask} onOpenChange={() => setSelectedTask(null)}>
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle>Task Details</DialogTitle>
            <DialogDescription>{selectedTaskData?.name}</DialogDescription>
          </DialogHeader>
          {selectedTaskData && (
            <div className="space-y-4">
              <div>
                <label className="text-sm font-medium text-foreground">Task Name</label>
                <p className="text-foreground mt-1">{selectedTaskData.name}</p>
              </div>
              <div>
                <label className="text-sm font-medium text-foreground">Current Status</label>
                <p className="text-foreground mt-1 capitalize">{selectedTaskData.status.replace('-', ' ')}</p>
              </div>
              {selectedTaskData.remarks && (
                <div>
                  <label className="text-sm font-medium text-foreground">Remarks</label>
                  <p className="text-foreground/70 mt-1 text-sm">{selectedTaskData.remarks}</p>
                </div>
              )}
              <div>
                <label className="text-sm font-medium text-foreground">Add Remarks</label>
                <Textarea
                  value={remarks}
                  onChange={(e) => setRemarks(e.target.value)}
                  placeholder="Add notes for this update..."
                  className="mt-2 min-h-20"
                />
              </div>
              <div className="space-y-2 border-t border-border pt-4">
                <label className="text-sm font-medium text-foreground">Change Status</label>
                <div className="flex flex-wrap gap-2">
                  {statusOrder
                    .filter((s) => s !== selectedTaskData.status)
                    .map((status) => (
                      <Button
                        key={status}
                        size="sm"
                        onClick={() => handleStatusChange(status)}
                        variant="outline"
                        className="capitalize"
                      >
                        {status.replace('-', ' ')}
                      </Button>
                    ))}
                </div>
              </div>
              
              <div className="flex gap-2 pt-4 border-t border-border">
                <Button 
                  onClick={handleSave} 
                  disabled={isSaving || !remarks.trim()}
                  className="flex-1"
                >
                  {isSaving ? (
                    <>
                      <div className="w-4 h-4 mr-2 border-2 border-white border-t-transparent rounded-full animate-spin" />
                      Saving...
                    </>
                  ) : (
                    <>
                      <CheckCircle2 className="w-4 h-4 mr-2" />
                      Save
                    </>
                  )}
                </Button>
                <Button onClick={() => setSelectedTask(null)} variant="ghost" className="flex-1">
                  Close
                </Button>
              </div>
            </div>
          )}
        </DialogContent>
      </Dialog>
    </>
  );
}
