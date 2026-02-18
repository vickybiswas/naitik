'use client';

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { getDataService } from '@/lib/services/dataService';
import type * as Types from '@/lib/types/generated';

interface DataContextType {
  users: Types.User[];
  roles: Types.Role[];
  events: Types.Event[];
  tasks: Types.Task[];
  workflows: Types.Workflow[];
  audit: Types.Audit[];
  notifications: Types.Notification[];
  loading: boolean;
  isLiveMode: boolean;
  setLiveMode: (live: boolean) => void;
  updateTask: (id: string, updates: Partial<Types.Task>) => Promise<Types.Task | null>;
  createEvent: (data: Omit<Types.Event, 'id' | 'created_at' | 'updated_at'>) => Promise<Types.Event | null>;
  addAuditEntry: (entry: Omit<Types.Audit, 'id' | 'timestamp'>) => void;
  refetchData: () => Promise<void>;
}

const DataContext = createContext<DataContextType | undefined>(undefined);

export function DataProvider({ children }: { children: ReactNode }) {
  const [users, setUsers] = useState<Types.User[]>([]);
  const [roles, setRoles] = useState<Types.Role[]>([]);
  const [events, setEvents] = useState<Types.Event[]>([]);
  const [tasks, setTasks] = useState<Types.Task[]>([]);
  const [workflows, setWorkflows] = useState<Types.Workflow[]>([]);
  const [audit, setAudit] = useState<Types.Audit[]>([]);
  const [notifications, setNotifications] = useState<Types.Notification[]>([]);
  const [loading, setLoading] = useState(true);
  const dataService = getDataService();
  const [isLiveMode, setIsLiveMode] = useState(false);

  useEffect(() => {
    setIsLiveMode(dataService.getMode());
  }, []);

  const refetchData = async () => {
    setLoading(true);
    try {
      const [usersData, rolesData, eventsData, tasksData, workflowsData, auditData, notificationsData] =
        await Promise.all([
          dataService.getUsers(),
          dataService.getRoles(),
          dataService.getEvents(),
          dataService.getTasks(),
          dataService.getWorkflows(),
          dataService.getAudit(),
          dataService.getNotifications(),
        ]);

      setUsers(usersData);
      setRoles(rolesData);
      setEvents(eventsData);
      setTasks(tasksData);
      setWorkflows(workflowsData);
      setAudit(auditData);
      setNotifications(notificationsData);
    } catch (error) {
      console.error('Failed to fetch data:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    refetchData();
  }, []);

  const handleSetLiveMode = (live: boolean) => {
    dataService.setMode(live);
    setIsLiveMode(live);
    refetchData();
  };

  const handleUpdateTask = async (id: string, updates: Partial<Types.Task>) => {
    const result = await dataService.updateTask(id, updates);
    if (result) {
      setTasks(tasks.map(t => t.id === id ? result : t));
    }
    return result;
  };

  const handleCreateEvent = async (data: Omit<Types.Event, 'id' | 'created_at' | 'updated_at'>) => {
    const result = await dataService.createEvent(data);
    if (result) {
      setEvents([...events, result]);
    }
    return result;
  };

  const handleAddAuditEntry = (entry: Omit<Types.Audit, 'id' | 'timestamp'>) => {
    const newAuditEntry: Types.Audit = {
      ...entry,
      id: `audit-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
      timestamp: new Date().toISOString(),
    };
    setAudit([...audit, newAuditEntry]);
    console.log('[v0] Audit entry added:', newAuditEntry);
  };

  return (
    <DataContext.Provider
      value={{
        users,
        roles,
        events,
        tasks,
        workflows,
        audit,
        notifications,
        loading,
        isLiveMode,
        setLiveMode: handleSetLiveMode,
        updateTask: handleUpdateTask,
        createEvent: handleCreateEvent,
        addAuditEntry: handleAddAuditEntry,
        refetchData,
      }}
    >
      {children}
    </DataContext.Provider>
  );
}

export function useData() {
  const context = useContext(DataContext);
  if (!context) {
    throw new Error('useData must be used within DataProvider');
  }
  return context;
}
