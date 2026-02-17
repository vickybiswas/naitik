'use client';

import { useMemo } from 'react';
import { useData } from '@/lib/contexts/DataContext';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Calendar, Users } from 'lucide-react';

export default function EventsPage() {
  const data = useData();
  const events = data?.events || [];
  const tasks = data?.tasks || [];
  const users = data?.users || [];

  // Calculate event stats
  const eventStats = useMemo(() => {
    return events.map((event) => {
      const eventTasks = tasks.filter((t) => t.event_id === event.id);
      return {
        event,
        totalTasks: eventTasks.length,
        completedTasks: eventTasks.filter((t) => t.status === 'completed').length,
        inProgressTasks: eventTasks.filter((t) => t.status === 'in-progress').length,
        assignedUsers: new Set(eventTasks.map((t) => t.assigned_user_id)).size,
      };
    });
  }, [events, tasks]);

  return (
    <div className="flex-1 overflow-auto bg-background">
      <div className="p-8 space-y-8 max-w-7xl mx-auto">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-foreground">Events</h1>
          <p className="text-foreground/60 mt-2">Manage and monitor all events</p>
        </div>

        {/* Events Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {eventStats.map(({ event, totalTasks, completedTasks, inProgressTasks, assignedUsers }) => (
            <Card key={event.id} className="hover:shadow-lg transition cursor-pointer">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="space-y-2 flex-1">
                    <CardTitle className="text-lg">{event.name}</CardTitle>
                    <div className="flex items-center gap-2">
                      <Badge
                        className={`text-xs capitalize ${
                          event.status === 'planning'
                            ? 'bg-yellow-500/20 text-yellow-700 dark:text-yellow-400'
                            : event.status === 'in-progress'
                            ? 'bg-blue-500/20 text-blue-700 dark:text-blue-400'
                            : 'bg-red-500/20 text-red-700 dark:text-red-400'
                        }`}
                      >
                        {event.status}
                      </Badge>
                    </div>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* Task Stats */}
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-1 p-3 bg-muted/50 rounded-lg">
                    <p className="text-xs text-foreground/60">Total Tasks</p>
                    <p className="text-xl font-semibold text-foreground">{totalTasks}</p>
                  </div>
                  <div className="space-y-1 p-3 bg-muted/50 rounded-lg">
                    <p className="text-xs text-foreground/60">Completed</p>
                    <p className="text-xl font-semibold text-green-600 dark:text-green-400">{completedTasks}</p>
                  </div>
                  <div className="space-y-1 p-3 bg-muted/50 rounded-lg">
                    <p className="text-xs text-foreground/60">In Progress</p>
                    <p className="text-xl font-semibold text-blue-600 dark:text-blue-400">{inProgressTasks}</p>
                  </div>
                  <div className="space-y-1 p-3 bg-muted/50 rounded-lg">
                    <p className="text-xs text-foreground/60">Team Size</p>
                    <p className="text-xl font-semibold text-foreground">{assignedUsers}</p>
                  </div>
                </div>

                {/* Event Info */}
                <div className="space-y-3 pt-4 border-t border-border">
                  <div className="flex items-center gap-2 text-sm">
                    <Calendar className="w-4 h-4 text-foreground/60" />
                    <span className="text-foreground/80">
                      Created: {new Date(event.created_at).toLocaleDateString()}
                    </span>
                  </div>
                  <div className="flex items-center gap-2 text-sm">
                    <Users className="w-4 h-4 text-foreground/60" />
                    <span className="text-foreground/80">
                      Created by: {users.find((u) => u.id === event.created_by)?.name || 'Unknown'}
                    </span>
                  </div>
                </div>

                {/* Progress Bar */}
                <div className="pt-4 space-y-2">
                  <div className="flex justify-between text-xs text-foreground/60">
                    <span>Completion</span>
                    <span>{totalTasks === 0 ? '0' : Math.round((completedTasks / totalTasks) * 100)}%</span>
                  </div>
                  <div className="w-full bg-muted rounded-full h-2">
                    <div
                      className="bg-primary rounded-full h-2 transition-all duration-300"
                      style={{ width: `${totalTasks === 0 ? 0 : (completedTasks / totalTasks) * 100}%` }}
                    />
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* Empty State */}
        {eventStats.length === 0 && (
          <Card>
            <CardContent className="flex flex-col items-center justify-center py-16">
              <Calendar className="w-12 h-12 text-foreground/40 mb-4" />
              <p className="text-foreground/60 text-center">No events found. Create one to get started.</p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
