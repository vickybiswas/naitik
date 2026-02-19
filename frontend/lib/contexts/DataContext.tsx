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
  permissions: Types.Permission[];
  loading: boolean;
  isLiveMode: boolean;
  setLiveMode: (live: boolean) => void;
  updateTask: (id: string, updates: Partial<Types.Task>) => Promise<Types.Task | null>;
  createTask: (data: any) => Promise<Types.Task | null>;
  deleteTask: (id: string) => Promise<boolean>;
  createEvent: (data: Omit<Types.Event, 'id' | 'created_at' | 'updated_at'>) => Promise<Types.Event | null>;
  updateEvent: (id: string, updates: Partial<Types.Event>) => Promise<Types.Event | null>;
  deleteEvent: (id: string) => Promise<boolean>;
  createUser: (data: Omit<Types.User, 'id' | 'created_at'>) => Promise<Types.User | null>;
  updateUser: (id: string, updates: Partial<Types.User>) => Promise<Types.User | null>;
  deleteUser: (id: string) => Promise<boolean>;
  createRole: (data: Omit<Types.Role, 'id'>) => Promise<Types.Role | null>;
  updateRole: (id: string, updates: Partial<Types.Role>) => Promise<Types.Role | null>;
  deleteRole: (id: string) => Promise<boolean>;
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
  const [permissions, setPermissions] = useState<Types.Permission[]>([]);
  const [loading, setLoading] = useState(true);
  const dataService = getDataService();
  const [isLiveMode, setIsLiveMode] = useState(false);

  useEffect(() => {
    setIsLiveMode(dataService.getMode());
  }, []);

  const refetchData = async () => {
    setLoading(true);
    try {
      const results = await Promise.allSettled([
        dataService.getUsers(),
        dataService.getRoles(),
        dataService.getEvents(),
        dataService.getTasks(),
        dataService.getWorkflows(),
        dataService.getAudit(),
        dataService.getNotifications(),
        dataService.getPermissions(),
      ]);

      const [
        usersResult,
        rolesResult,
        eventsResult,
        tasksResult,
        workflowsResult,
        auditResult,
        notificationsResult,
        permissionsResult
      ] = results;

      if (usersResult.status === 'fulfilled') setUsers(usersResult.value || []);
      else console.error('Failed to fetch users:', usersResult.reason);

      if (rolesResult.status === 'fulfilled') setRoles(rolesResult.value || []);
      else console.error('Failed to fetch roles:', rolesResult.reason);

      if (eventsResult.status === 'fulfilled') setEvents(eventsResult.value || []);
      else console.error('Failed to fetch events:', eventsResult.reason);

      if (tasksResult.status === 'fulfilled') setTasks(tasksResult.value || []);
      else console.error('Failed to fetch tasks:', tasksResult.reason);

      if (workflowsResult.status === 'fulfilled') setWorkflows(workflowsResult.value || []);
      else console.error('Failed to fetch workflows:', workflowsResult.reason);

      if (auditResult.status === 'fulfilled') setAudit(auditResult.value || []);
      else console.error('Failed to fetch audit:', auditResult.reason);

      if (notificationsResult.status === 'fulfilled') setNotifications(notificationsResult.value || []);
      else console.error('Failed to fetch notifications:', notificationsResult.reason);

      if (permissionsResult.status === 'fulfilled') setPermissions(permissionsResult.value || []);
      else console.error('Failed to fetch permissions:', permissionsResult.reason);

    } catch (error) {
      console.error('Unexpected error in refetchData:', error);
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
      setTasks(tasks.map((t: Types.Task) => t.id === id ? result : t));
    }
    return result;
  };

  const handleCreateTask = async (data: any) => {
    const result = await dataService.createTask(data);
    if (result) {
      setTasks([...tasks, result]);
    }
    return result;
  };

  const handleDeleteTask = async (id: string) => {
    const result = await dataService.deleteTask(id);
    if (result) {
      setTasks(tasks.filter((t: Types.Task) => t.id !== id));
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

  const handleUpdateEvent = async (id: string, updates: Partial<Types.Event>) => {
    const result = await dataService.updateEvent(id, updates);
    if (result) {
      setEvents(events.map((e: Types.Event) => e.id === id ? result : e));
    }
    return result;
  };

  const handleDeleteEvent = async (id: string) => {
    const result = await dataService.deleteEvent(id);
    if (result) {
      setEvents(events.filter((e: Types.Event) => e.id !== id));
    }
    return result;
  };

  const handleCreateUser = async (data: any) => {
    const result = await dataService.createUser(data);
    if (result) {
      setUsers([...users, result]);
    }
    return result;
  };

  const handleUpdateUser = async (id: string, updates: Partial<Types.User>) => {
    const result = await dataService.updateUser(id, updates);
    if (result) {
      setUsers(users.map((u: Types.User) => u.id === id ? result : u));
    }
    return result;
  };

  const handleDeleteUser = async (id: string) => {
    const result = await dataService.deleteUser(id);
    if (result) {
      setUsers(users.filter((u: Types.User) => u.id !== id));
    }
    return result;
  };

  const handleCreateRole = async (data: Omit<Types.Role, 'id'>) => {
    const result = await dataService.createRole(data);
    if (result) {
      setRoles([...roles, result]);
    }
    return result;
  };

  const handleUpdateRole = async (id: string, updates: Partial<Types.Role>) => {
    const result = await dataService.updateRole(id, updates);
    if (result) {
      setRoles(roles.map((r: Types.Role) => r.id === id ? result : r));
    }
    return result;
  };

  const handleDeleteRole = async (id: string) => {
    const result = await dataService.deleteRole(id);
    if (result) {
      setRoles(roles.filter((r: Types.Role) => r.id !== id));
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
        createTask: handleCreateTask,
        deleteTask: handleDeleteTask,
        createEvent: handleCreateEvent,
        updateEvent: handleUpdateEvent,
        deleteEvent: handleDeleteEvent,
        createUser: handleCreateUser,
        updateUser: handleUpdateUser,
        deleteUser: handleDeleteUser,
        createRole: handleCreateRole,
        updateRole: handleUpdateRole,
        deleteRole: handleDeleteRole,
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
