'use client';

import { useState } from 'react';
import { useData } from '@/lib/contexts/DataContext';
import { useAuth } from '@/lib/auth/authContext';
import {
  Archive,
  Plus,
  MoreHorizontal,
  Trash2,
  Calendar,
  CheckCircle2,
  Clock,
  Users,
  AlertCircle,
  Edit2
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle, CardFooter } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger
} from '@/components/ui/dialog';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';

export default function EventsPage() {
  const { events, tasks, workflows, roles, permissions = [], loading, createEvent, updateEvent, deleteEvent, refetchData } = useData();
  const { user } = useAuth();
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    workflow_id: '',
    status: 'planning'
  });

  const [isEditDialogOpen, setIsEditDialogOpen] = useState(false);
  const [selectedEventId, setSelectedEventId] = useState<string | null>(null);

  const userRole = user ? roles.find(r => r.id === user.role_id) : null;



  const hasPermission = (action: 'create' | 'update' | 'delete') => {
    if (!userRole) return false;
    if (userRole.access_level === 'global') return true;

    return userRole.permissions.some(permId => {
      const perm = permissions.find(p => p.id === permId);
      return perm?.resource === 'event' && perm?.action === action;
    });
  };

  const canCreateEvent = hasPermission('create');
  const canUpdateEvent = hasPermission('update');
  const canDeleteEvent = hasPermission('delete');

  const handleCreateEvent = async () => {
    const success = await createEvent(formData as any);
    if (success) {
      setIsCreateDialogOpen(false);
      setFormData({ name: '', description: '', workflow_id: '', status: 'planning' });
      refetchData();
    }
  };

  const openEditEvent = (event: any) => {
    setSelectedEventId(event.id);
    setFormData({
      name: event.name,
      description: event.description || '',
      workflow_id: event.workflow_id,
      status: event.status
    });
    setIsEditDialogOpen(true);
  };

  const handleUpdateEvent = async () => {
    if (!selectedEventId) return;
    const success = await updateEvent(selectedEventId, formData);
    if (success) {
      setIsEditDialogOpen(false);
      setSelectedEventId(null);
      setFormData({ name: '', description: '', workflow_id: '', status: 'planning' });
      refetchData();
    }
  };

  const handleDeleteEvent = async (id: string) => {
    if (confirm('Are you sure you want to delete this event? All associated tasks will be removed.')) {
      await deleteEvent(id);
      refetchData();
    }
  };

  if (loading) return <div className="p-8">Loading events...</div>;

  return (
    <div className="p-8 space-y-8 max-w-7xl mx-auto">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight bg-gradient-to-r from-primary to-blue-600 bg-clip-text text-transparent">Events</h1>
          <p className="text-muted-foreground mt-2">Oversee and manage your active and planned events.</p>
        </div>

        {canCreateEvent && (
          <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
            <DialogTrigger asChild>
              <Button className="bg-primary hover:bg-primary/90 gap-2">
                <Plus className="w-4 h-4" />
                New Event
              </Button>
            </DialogTrigger>
            <DialogContent>
              <DialogHeader>
                <DialogTitle>Create New Event</DialogTitle>
                <DialogDescription>
                  Start a new event by selecting a workflow template.
                </DialogDescription>
              </DialogHeader>
              <div className="grid gap-4 py-4">
                <div className="grid gap-2">
                  <Label htmlFor="create-name">Event Name</Label>
                  <Input
                    id="create-name"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    placeholder="e.g. Annual Gala 2024"
                  />
                </div>
                <div className="grid gap-2">
                  <Label htmlFor="create-workflow">Workflow Template</Label>
                  <Select
                    value={formData.workflow_id}
                    onValueChange={(val) => setFormData({ ...formData, workflow_id: val })}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Select template" />
                    </SelectTrigger>
                    <SelectContent>
                      {workflows.map(w => (
                        <SelectItem key={w.id} value={w.id}>{w.name}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <div className="grid gap-2">
                  <Label htmlFor="create-desc">Description</Label>
                  <Input
                    id="create-desc"
                    value={formData.description}
                    onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  />
                </div>
              </div>
              <DialogFooter>
                <Button variant="outline" onClick={() => setIsCreateDialogOpen(false)}>Cancel</Button>
                <Button onClick={handleCreateEvent}>Initialize Event</Button>
              </DialogFooter>
            </DialogContent>
          </Dialog>
        )}
      </div>

      <Dialog open={isEditDialogOpen} onOpenChange={setIsEditDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Edit Event</DialogTitle>
            <DialogDescription>
              Update event details and status.
            </DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="grid gap-2">
              <Label htmlFor="edit-name">Event Name</Label>
              <Input
                id="edit-name"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="edit-status">Status</Label>
              <Select
                value={formData.status}
                onValueChange={(val) => setFormData({ ...formData, status: val })}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Select status" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="planning">Planning</SelectItem>
                  <SelectItem value="in-progress">In Progress</SelectItem>
                  <SelectItem value="completed">Completed</SelectItem>
                  <SelectItem value="cancelled">Cancelled</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="grid gap-2">
              <Label htmlFor="edit-desc">Description</Label>
              <Input
                id="edit-desc"
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setIsEditDialogOpen(false)}>Cancel</Button>
            <Button onClick={handleUpdateEvent}>Save Changes</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {events.map((event) => {
          const eventTasks = tasks.filter(t => t.event_id === event.id);
          const completedTasks = eventTasks.filter(t => t.status === 'completed').length;
          const progress = eventTasks.length > 0 ? (completedTasks / eventTasks.length) * 100 : 0;

          return (
            <Card key={event.id} className="group border-primary/10 bg-card/50 backdrop-blur-sm hover:border-primary/30 transition-all">
              <CardHeader className="pb-3">
                <div className="flex justify-between items-start">
                  <div className="p-2 rounded-lg bg-primary/10 text-primary">
                    <Archive className="w-5 h-5" />
                  </div>
                  <div className="flex gap-2">
                    <Badge variant="outline" className="capitalize bg-background/50 border-primary/10">
                      {event.status}
                    </Badge>
                    {(canUpdateEvent || canDeleteEvent) && (
                      <DropdownMenu>
                        <DropdownMenuTrigger asChild>
                          <Button variant="ghost" size="icon" className="h-8 w-8">
                            <MoreHorizontal className="w-4 h-4" />
                          </Button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end">
                          {canUpdateEvent && (
                            <DropdownMenuItem onClick={() => openEditEvent(event)}>
                              <Edit2 className="mr-2 h-4 w-4" />
                              Edit Event
                            </DropdownMenuItem>
                          )}
                          {canDeleteEvent && (
                            <DropdownMenuItem
                              className="text-destructive focus:bg-destructive/10"
                              onClick={() => handleDeleteEvent(event.id)}
                            >
                              <Trash2 className="mr-2 h-4 w-4" />
                              Delete Event
                            </DropdownMenuItem>
                          )}
                        </DropdownMenuContent>
                      </DropdownMenu>
                    )}
                  </div>
                </div>
                <CardTitle className="mt-4 text-xl font-bold">{event.name}</CardTitle>
                <CardDescription className="line-clamp-2">{event.description}</CardDescription>
              </CardHeader>
              <CardContent className="pb-4">
                <div className="space-y-4">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-muted-foreground flex items-center gap-2">
                      <CheckCircle2 className="w-4 h-4 text-green-500" />
                      Tasks Progress
                    </span>
                    <span className="font-semibold">{completedTasks}/{eventTasks.length}</span>
                  </div>
                  <div className="h-2 w-full bg-primary/10 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-primary transition-all duration-500"
                      style={{ width: `${progress}%` }}
                    />
                  </div>
                  <div className="flex items-center gap-4 text-xs text-muted-foreground">
                    <div className="flex items-center gap-1">
                      <Clock className="w-3 h-3" />
                      Started {new Date(event.created_at).toLocaleDateString()}
                    </div>
                  </div>
                </div>
              </CardContent>
              <CardFooter className="pt-0">
                <Button variant="ghost" className="w-full justify-between group/btn text-primary hover:bg-primary/5">
                  Manage Workflow
                  <Plus className="w-4 h-4 opacity-0 group-hover/btn:opacity-100 transition-opacity" />
                </Button>
              </CardFooter>
            </Card>
          );
        })}
      </div>
    </div>
  );
}
