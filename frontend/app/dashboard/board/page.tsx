'use client';

import { useState, useMemo, useEffect, useRef, useCallback } from 'react';
import { useData } from '@/lib/contexts/DataContext';
import { useAuth } from '@/lib/auth/authContext';
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle
} from '@/components/ui/card';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogFooter,
  DialogTrigger
} from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import {
  CheckCircle2,
  Plus,
  Trash2,
  MoreVertical,
  Clock,
  AlertCircle,
  Filter,
  User
} from 'lucide-react';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { Badge } from '@/components/ui/badge';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';

import invariant from 'invariant';
import {
  draggable,
  dropTargetForElements,
  monitorForElements,
} from '@atlaskit/pragmatic-drag-and-drop/element/adapter';

const statusOrder = ['pending', 'in-progress', 'blocked', 'validate', 'done'];
const statusColors = {
  pending: 'bg-yellow-500/10 text-yellow-600 border-yellow-500/20',
  'in-progress': 'bg-blue-500/10 text-blue-600 border-blue-500/20',
  blocked: 'bg-red-500/10 text-red-600 border-red-500/20',
  validate: 'bg-purple-500/10 text-purple-600 border-purple-500/20',
  done: 'bg-green-500/10 text-green-600 border-green-500/20',
};

// --- Draggable Task Component ---
function DraggableTask({ task, index, canDeleteTask, handleDeleteTask, setSelectedTask }: any) {
  const ref = useRef<HTMLDivElement>(null);
  const [dragging, setDragging] = useState(false);

  useEffect(() => {
    const el = ref.current;
    invariant(el, 'DraggableTask: ref not set');

    return draggable({
      element: el,
      getInitialData: () => ({ taskId: task.id, status: task.status }),
      onDragStart: () => setDragging(true),
      onDrop: () => setDragging(false),
    });
  }, [task]);

  return (
    <div ref={ref} className={`transition-opacity ${dragging ? 'opacity-50' : 'opacity-100'}`}>
      <Card
        className="group relative cursor-pointer border-primary/10 bg-card/50 hover:border-primary/30 hover:shadow-lg transition-all"
        onClick={() => setSelectedTask(task.id)}
      >
        <CardHeader className="p-4 pb-2">
          <div className="flex justify-between items-start">
            <p className="text-sm font-bold line-clamp-2 pr-6 leading-snug">{task.name}</p>
            {canDeleteTask && (
              <DropdownMenu>
                <DropdownMenuTrigger asChild onClick={(e) => e.stopPropagation()}>
                  <Button variant="ghost" size="icon" className="h-6 w-6 absolute top-3 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
                    <MoreVertical className="w-3 h-3" />
                  </Button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end">
                  <DropdownMenuItem
                    className="text-destructive"
                    onClick={(e) => {
                      e.stopPropagation();
                      handleDeleteTask(task.id);
                    }}
                  >
                    <Trash2 className="w-3 h-3 mr-2" />
                    Delete
                  </DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            )}
          </div>
        </CardHeader>
        <CardContent className="p-4 pt-0 space-y-3">
          <p className="text-[11px] text-muted-foreground line-clamp-2 mt-1">
            {task.description || 'No description provided.'}
          </p>
          <div className="flex items-center justify-between pt-2">
            <div className="flex -space-x-2">
              <div className="h-6 w-6 rounded-full border-2 border-background bg-primary/10 flex items-center justify-center">
                <User className="w-3 h-3 text-primary" />
              </div>
            </div>
            <div className="flex items-center gap-1.5 text-[10px] text-muted-foreground">
              <Clock className="w-3 h-3" />
              {new Date(task.updated_at).toLocaleDateString()}
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

// --- Droppable Column Component ---
function DroppableColumn({ status, children }: { status: string, children: React.ReactNode }) {
  const ref = useRef<HTMLDivElement>(null);
  const [isDraggedOver, setIsDraggedOver] = useState(false);

  useEffect(() => {
    const el = ref.current;
    invariant(el, 'DroppableColumn: ref not set');

    return dropTargetForElements({
      element: el,
      getData: () => ({ status }),
      onDragEnter: () => setIsDraggedOver(true),
      onDragLeave: () => setIsDraggedOver(false),
      onDrop: () => setIsDraggedOver(false),
    });
  }, [status]);

  return (
    <div
      ref={ref}
      className={`flex flex-col gap-3 min-h-[500px] p-3 rounded-xl border border-primary/5 transition-colors ${isDraggedOver ? 'bg-primary/5' : 'bg-muted/30'
        }`}
    >
      {children}
    </div>
  );
}

export default function KanbanBoardPage() {
  const { user } = useAuth();
  const {
    tasks,
    events,
    updateTask,
    createTask,
    deleteTask,
    addAuditEntry,
    refetchData,
    loading
  } = useData();

  const [selectedTask, setSelectedTask] = useState<string | null>(null);
  const [selectedEventId, setSelectedEventId] = useState<string>('');
  const [remarks, setRemarks] = useState('');
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [pendingTransition, setPendingTransition] = useState<{ taskId: string, newStatus: string, oldStatus: string } | null>(null);

  const [newTaskData, setNewTaskData] = useState({
    name: '',
    description: '',
    event_id: '',
    status: 'pending'
  });

  // RBAC Checks
  const canCreateTask = user?.permissions?.some((p: any) => p.resource === 'task' && p.action === 'create') || user?.role_access_level === 'global';
  const canDeleteTask = user?.permissions?.some((p: any) => p.resource === 'task' && p.action === 'delete') || user?.role_access_level === 'global';
  const canUpdateTask = user?.permissions?.some((p: any) => p.resource === 'task' && p.action === 'update') || user?.role_access_level === 'global';

  // Monitor for Drop Events
  useEffect(() => {
    return monitorForElements({
      onDrop: async ({ source, location }: { source: { data: Record<string, unknown> }, location: { current: { dropTargets: Array<{ data: Record<string, unknown> }> } } }) => {
        const destination = location.current.dropTargets[0];
        if (!destination) return;

        const taskId = source.data.taskId as string;
        const newStatus = destination.data.status as string;
        const currentStatus = source.data.status as string;

        if (newStatus === currentStatus) return;

        if (taskId && user) {
          setPendingTransition({ taskId, newStatus, oldStatus: currentStatus });
          setRemarks('');
        }
      },
    });
  }, [updateTask, user, addAuditEntry, refetchData]);

  const activeEvents = useMemo(() => events.filter((e) => e.status !== 'completed'), [events]);

  useMemo(() => {
    if (!selectedEventId && activeEvents.length > 0) {
      setSelectedEventId(activeEvents[0].id);
    }
  }, [activeEvents, selectedEventId]);

  const eventTasks = useMemo(() => {
    return tasks.filter((t) => !selectedEventId || t.event_id === selectedEventId);
  }, [tasks, selectedEventId]);

  const tasksByStatus = useMemo(() => {
    return statusOrder.reduce((acc, status) => {
      acc[status] = eventTasks.filter((t) => t.status === status);
      return acc;
    }, {} as Record<string, typeof eventTasks>);
  }, [eventTasks]);

  const selectedTaskData = tasks.find((t) => t.id === selectedTask);

  const handleStatusChange = async (newStatus: string) => {
    if (selectedTask && updateTask && user) {
      const task = tasks.find((t) => t.id === selectedTask);
      setPendingTransition({ taskId: selectedTask, newStatus, oldStatus: task?.status || '' });
      setRemarks('');
      setSelectedTask(null);
    }
  };

  const confirmTransition = async () => {
    if (pendingTransition && updateTask && user) {
      // Log audit
      await addAuditEntry({
        task_id: pendingTransition.taskId,
        action: 'status_changed',
        user_id: user.id,
        old_value: pendingTransition.oldStatus,
        new_value: pendingTransition.newStatus,
        remarks: remarks || `Moved from ${pendingTransition.oldStatus} to ${pendingTransition.newStatus} on board`,
      });

      // Update Task & Assign to current user
      await updateTask(pendingTransition.taskId, {
        status: pendingTransition.newStatus as any,
        assigned_user_id: user.id
      });

      setPendingTransition(null);
      setRemarks('');
      refetchData();
    }
  };

  const handleCreateTask = async () => {
    const success = await createTask({
      ...newTaskData,
      event_id: selectedEventId || newTaskData.event_id
    });
    if (success) {
      setIsCreateDialogOpen(false);
      setNewTaskData({ name: '', description: '', event_id: '', status: 'pending' });
      refetchData();
    }
  };

  const handleDeleteTask = async (id: string) => {
    if (confirm('Are you sure you want to delete this task?')) {
      await deleteTask(id);
      refetchData();
    }
  };

  if (loading) return <div className="p-8">Loading board...</div>;

  return (
    <div className="flex-1 space-y-8 p-8 pt-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold tracking-tight bg-gradient-to-r from-primary to-blue-600 bg-clip-text text-transparent">Kanban Board</h2>
          <p className="text-muted-foreground mt-1">Track and manage task progress across events.</p>
        </div>

        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2 bg-muted/50 p-1 rounded-lg border border-primary/10">
            <Filter className="w-4 h-4 ml-2 text-muted-foreground" />
            <Select value={selectedEventId} onValueChange={setSelectedEventId}>
              <SelectTrigger className="w-[200px] border-none bg-transparent focus:ring-0">
                <SelectValue placeholder="All Events" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="null">All Events</SelectItem>
                {activeEvents.map(e => (
                  <SelectItem key={e.id} value={e.id}>{e.name}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {canCreateTask && (
            <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
              <DialogTrigger asChild>
                <Button className="bg-primary hover:bg-primary/90 gap-2">
                  <Plus className="w-4 h-4" />
                  Add Task
                </Button>
              </DialogTrigger>
              <DialogContent>
                <DialogHeader>
                  <DialogTitle>Create New Task</DialogTitle>
                  <DialogDescription>Add a standalone task to an event.</DialogDescription>
                </DialogHeader>
                <div className="grid gap-4 py-4">
                  <div className="grid gap-2">
                    <Label htmlFor="t-name">Task Name</Label>
                    <Input
                      id="t-name"
                      value={newTaskData.name}
                      onChange={(e) => setNewTaskData({ ...newTaskData, name: e.target.value })}
                    />
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="t-event">Event</Label>
                    <Select
                      value={newTaskData.event_id || selectedEventId}
                      onValueChange={(val) => setNewTaskData({ ...newTaskData, event_id: val })}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="Select Event" />
                      </SelectTrigger>
                      <SelectContent>
                        {activeEvents.map(e => (
                          <SelectItem key={e.id} value={e.id}>{e.name}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="grid gap-2">
                    <Label htmlFor="t-desc">Description</Label>
                    <Textarea
                      id="t-desc"
                      value={newTaskData.description}
                      onChange={(e) => setNewTaskData({ ...newTaskData, description: e.target.value })}
                    />
                  </div>
                </div>
                <DialogFooter>
                  <Button variant="outline" onClick={() => setIsCreateDialogOpen(false)}>Cancel</Button>
                  <Button onClick={handleCreateTask}>Add Task</Button>
                </DialogFooter>
              </DialogContent>
            </Dialog>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6">
        {statusOrder.map((status) => (
          <div key={status} className="flex flex-col gap-4">
            <div className="flex items-center justify-between px-2">
              <h3 className="font-bold uppercase tracking-wider text-xs text-muted-foreground flex items-center gap-2">
                <div className={`w-2 h-2 rounded-full ${statusColors[status as keyof typeof statusColors].split(' ')[0]}`} />
                {status.replace('-', ' ')}
              </h3>
              <Badge variant="secondary" className="bg-muted text-muted-foreground font-normal">
                {tasksByStatus[status].length}
              </Badge>
            </div>

            <DroppableColumn status={status}>
              {tasksByStatus[status].map((task, index) => (
                <DraggableTask
                  key={task.id}
                  task={task}
                  index={index}
                  canDeleteTask={canDeleteTask}
                  handleDeleteTask={handleDeleteTask}
                  setSelectedTask={setSelectedTask}
                />
              ))}
            </DroppableColumn>
          </div>
        ))}
      </div>

      <Dialog open={!!pendingTransition} onOpenChange={(open) => !open && setPendingTransition(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Confirm Status Change</DialogTitle>
            <DialogDescription>
              Moving task to <span className="font-bold uppercase">{pendingTransition?.newStatus}</span>.
              This will assign the task to you.
            </DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="grid gap-2">
              <Label>Remarks</Label>
              <Textarea
                placeholder="Add necessary remarks for this transition..."
                value={remarks}
                onChange={(e) => setRemarks(e.target.value)}
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setPendingTransition(null)}>Cancel</Button>
            <Button onClick={confirmTransition}>Confirm & Save</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog open={!!selectedTask} onOpenChange={() => setSelectedTask(null)}>
        <DialogContent className="sm:max-w-[500px]">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              <CheckCircle2 className="w-5 h-5 text-primary" />
              Task Details
            </DialogTitle>
            <DialogDescription>View and update task progress.</DialogDescription>
          </DialogHeader>

          {selectedTaskData && (
            <div className="space-y-6 py-4">
              <div className="space-y-1">
                <Label className="text-xs text-muted-foreground uppercase font-bold">Event</Label>
                <p className="text-sm font-medium">{events.find(e => e.id === selectedTaskData.event_id)?.name}</p>
              </div>

              <div className="space-y-1">
                <Label className="text-xs text-muted-foreground uppercase font-bold">Status History</Label>
                <div className="flex flex-wrap gap-2 pt-1">
                  {statusOrder.map(s => (
                    <Button
                      key={s}
                      size="sm"
                      variant={selectedTaskData.status === s ? 'default' : 'outline'}
                      className={`capitalize text-xs h-7 ${selectedTaskData.status === s ? '' : 'hover:bg-primary/5'}`}
                      disabled={!canUpdateTask}
                      onClick={() => handleStatusChange(s)}
                    >
                      {s.replace('-', ' ')}
                    </Button>
                  ))}
                </div>
              </div>

              <div className="space-y-2">
                <Label className="text-xs text-muted-foreground uppercase font-bold">Process Remarks</Label>
                <Textarea
                  placeholder="Notes about this task update..."
                  value={remarks}
                  onChange={(e) => setRemarks(e.target.value)}
                  className="min-h-[100px] border-primary/10 bg-muted/20"
                />
              </div>
            </div>
          )}

          <DialogFooter>
            <Button variant="outline" onClick={() => setSelectedTask(null)}>Close</Button>
            {canUpdateTask && (
              <Button
                onClick={async () => {
                  if (selectedTaskData && remarks.trim()) {
                    await updateTask(selectedTaskData.id, { remarks });
                    setRemarks('');
                    setSelectedTask(null);
                    refetchData();
                  }
                }}
              >
                Save Transitions
              </Button>
            )}
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
