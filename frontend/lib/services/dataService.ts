'use client';

import { z } from 'zod';
import type * as Types from '@/lib/types/generated';
import * as Schemas from '@/lib/validators/schemas';

// Deterministic random generator (seeded for consistency)
class SeededRandom {
  private seed: number;

  constructor(seed: number) {
    this.seed = seed;
  }

  next(): number {
    this.seed = (this.seed * 9301 + 49297) % 233280;
    return this.seed / 233280;
  }

  choice<T>(array: T[]): T {
    return array[Math.floor(this.next() * array.length)];
  }

  range(min: number, max: number): number {
    return Math.floor(this.next() * (max - min + 1)) + min;
  }

  string(length: number): string {
    const chars = 'abcdefghijklmnopqrstuvwxyz0123456789';
    let result = '';
    for (let i = 0; i < length; i++) {
      result += chars[Math.floor(this.next() * chars.length)];
    }
    return result;
  }

  email(): string {
    const domains = ['gmail.com', 'naitik.com', 'company.com'];
    return `${this.string(8)}@${this.choice(domains)}`;
  }

  timestamp(): string {
    const base = new Date('2024-01-01').getTime();
    const now = Date.now();
    const random = base + this.next() * (now - base);
    return new Date(random).toISOString();
  }
}

// Mock data generator
class MockDataGenerator {
  private rng: SeededRandom;

  constructor(seed: number = 42) {
    this.rng = new SeededRandom(seed);
  }

  generateUsers(): Types.User[] {
    const firstNames = ['Alice', 'Bob', 'Charlie', 'Diana', 'Evan'];
    const lastNames = ['Johnson', 'Smith', 'Williams', 'Brown', 'Jones'];

    return firstNames.map((first, idx) => {
      const id = `user-${String(idx + 1).padStart(3, '0')}`;
      return {
        id,
        email: `${first.toLowerCase()}@naitik.com`,
        name: `${first} ${lastNames[idx]}`,
        role_id: this.getRoleForUser(idx),
        created_at: this.rng.timestamp(),
      };
    });
  }

  private getRoleForUser(index: number): string {
    const roles = ['role-admin', 'role-manager', 'role-coordinator', 'role-executor', 'role-viewer'];
    return roles[index % roles.length];
  }

  generateRoles(): Types.Role[] {
    return [
      {
        id: 'role-admin',
        name: 'Administrator',
        access_level: 'global',
        permissions: ['perm-all'],
      },
      {
        id: 'role-manager',
        name: 'Event Manager',
        access_level: 'event',
        permissions: ['perm-create-tasks', 'perm-edit-tasks', 'perm-view-audit'],
      },
      {
        id: 'role-coordinator',
        name: 'Coordinator',
        access_level: 'event',
        permissions: ['perm-create-tasks', 'perm-edit-tasks'],
      },
      {
        id: 'role-executor',
        name: 'Executor',
        access_level: 'event',
        permissions: ['perm-update-task-status'],
      },
      {
        id: 'role-viewer',
        name: 'Viewer',
        access_level: 'view-only',
        permissions: ['perm-view-tasks'],
      },
    ];
  }

  generatePermissions(): Types.Permission[] {
    return [
      { id: 'perm-all', resource: 'task', action: 'create' },
      { id: 'perm-create-tasks', resource: 'task', action: 'create' },
      { id: 'perm-edit-tasks', resource: 'task', action: 'update' },
      { id: 'perm-update-task-status', resource: 'task', action: 'update' },
      { id: 'perm-view-tasks', resource: 'task', action: 'read' },
      { id: 'perm-view-audit', resource: 'audit', action: 'read' },
    ];
  }

  generateWorkflows(): Types.Workflow[] {
    const workflows: Types.Workflow[] = [];

    for (let i = 0; i < 3; i++) {
      const id = `workflow-${String(i + 1).padStart(3, '0')}`;
      workflows.push({
        id,
        name: `Workflow Template ${i + 1}`,
        template_id: id,
        is_template: true,
        dag_definition: {
          nodes: [
            { id: `node-${i}-1`, task_name: 'Planning' },
            { id: `node-${i}-2`, task_name: 'Setup' },
            { id: `node-${i}-3`, task_name: 'Execution' },
            { id: `node-${i}-4`, task_name: 'Closure' },
          ],
          edges: [
            { from: `node-${i}-1`, to: `node-${i}-2` },
            { from: `node-${i}-2`, to: `node-${i}-3` },
            { from: `node-${i}-3`, to: `node-${i}-4` },
          ],
        },
        created_by: 'user-001',
        created_at: this.rng.timestamp(),
      });
    }

    return workflows;
  }

  generateEvents(): Types.Event[] {
    const eventNames = ['Annual Conference', 'Product Launch', 'Team Offsite', 'Client Summit'];
    const statuses: Array<'planning' | 'in-progress' | 'completed' | 'cancelled'> = ['planning', 'in-progress', 'completed'];

    return eventNames.map((name, idx) => ({
      id: `event-${String(idx + 1).padStart(3, '0')}`,
      name,
      description: `${name} event planning and execution`,
      status: statuses[idx % statuses.length],
      workflow_id: `workflow-${(idx % 3) + 1}`,
      created_by: 'user-001',
      created_at: this.rng.timestamp(),
      updated_at: this.rng.timestamp(),
    }));
  }

  generateTasks(events: Types.Event[]): Types.Task[] {
    const taskTemplates = [
      'Venue Booking',
      'Catering Arrangement',
      'Invitations',
      'Audio/Visual Setup',
      'Registration',
      'Signage',
      'Parking',
      'Security',
    ];

    const statuses: Array<'pending' | 'in-progress' | 'blocked' | 'done'> = ['pending', 'in-progress', 'blocked', 'done'];
    const priorities: Array<'low' | 'medium' | 'high' | 'critical'> = ['low', 'medium', 'high'];
    const users = this.generateUsers();
    const tasks: Types.Task[] = [];

    events.forEach((event, eventIdx) => {
      taskTemplates.forEach((template, taskIdx) => {
        const taskId = `task-${eventIdx}-${taskIdx}`;
        tasks.push({
          id: taskId,
          event_id: event.id,
          name: template,
          description: `${template} for ${event.name}`,
          status: statuses[this.rng.range(0, 3)],
          assigned_user_id: users[this.rng.range(0, users.length - 1)].id,
          role_id: this.getRoleForUser(taskIdx),
          priority: priorities[this.rng.range(0, 2)],
          dependencies: taskIdx > 0 ? [`task-${eventIdx}-${taskIdx - 1}`] : [],
          remarks: `Task ${taskIdx + 1} for event ${eventIdx + 1}`,
          created_at: this.rng.timestamp(),
          updated_at: this.rng.timestamp(),
        });
      });
    });

    return tasks;
  }

  generateAudit(tasks: Types.Task[]): Types.Audit[] {
    const audit: Types.Audit[] = [];
    const actions: Array<'created' | 'status_changed' | 'assigned' | 'comment_added' | 'deleted'> = ['created', 'status_changed', 'assigned', 'comment_added'];

    tasks.slice(0, 5).forEach((task, idx) => {
      audit.push({
        id: `audit-${idx}`,
        task_id: task.id,
        action: actions[idx % actions.length],
        user_id: `user-${(idx % 5) + 1}`,
        remarks: `Action taken on ${task.name}`,
        timestamp: this.rng.timestamp(),
      });
    });

    return audit;
  }

  generateNotifications(users: Types.User[], tasks: Types.Task[]): Types.Notification[] {
    const types: Array<'task_assigned' | 'task_completed' | 'status_changed' | 'dependency_ready' | 'urgent_update'> =
      ['task_assigned', 'task_completed', 'status_changed'];

    return users.slice(0, 3).map((user, idx) => ({
      id: `notif-${idx}`,
      type: types[idx % types.length],
      task_id: tasks[idx % tasks.length]?.id,
      user_id: user.id,
      title: `Notification for ${user.name}`,
      message: 'You have an update',
      read: false,
      created_at: this.rng.timestamp(),
    }));
  }

  generate() {
    const users = this.generateUsers();
    const roles = this.generateRoles();
    const permissions = this.generatePermissions();
    const workflows = this.generateWorkflows();
    const events = this.generateEvents();
    const tasks = this.generateTasks(events);
    const audit = this.generateAudit(tasks);
    const notifications = this.generateNotifications(users, tasks);

    return {
      users,
      roles,
      permissions,
      workflows,
      events,
      tasks,
      audit,
      notifications,
    };
  }
}

// Main Data Service
export class DataService {
  private mockData: ReturnType<MockDataGenerator['generate']> | null = null;
  private isLiveMode: boolean = false;

  constructor() {
    this.mockData = new MockDataGenerator().generate();
    this.initializeMode();
  }

  private initializeMode() {
    if (typeof window !== 'undefined') {
      const savedMode = localStorage.getItem('naitik_mode');
      this.isLiveMode = savedMode === 'live';

      // Cleanup stale port 3000 endpoint if present
      const savedEndpoint = localStorage.getItem('naitik_api_endpoint');
      if (savedEndpoint && savedEndpoint.includes(':3000')) {
        console.log('Cleaning up stale API endpoint from localStorage');
        localStorage.removeItem('naitik_api_endpoint');
      }
    }
  }

  setMode(liveMode: boolean) {
    this.isLiveMode = liveMode;
    if (typeof window !== 'undefined') {
      localStorage.setItem('naitik_mode', liveMode ? 'live' : 'mock');
    }
  }

  getMode(): boolean {
    return this.isLiveMode;
  }

  async login(credentials: Types.LoginRequest): Promise<Types.AuthToken> {
    if (this.isLiveMode) {
      return this.postToAPI('/auth/login', credentials);
    }

    // Mock mode
    const user = this.mockData?.users.find(u => u.email === credentials.email);
    if (user && credentials.password === 'demo') {
      return {
        access_token: `mock-token-${user.id}`,
        token_type: 'bearer',
        expires_in: 3600,
        user_id: user.id
      };
    }

    throw new Error('Invalid credentials');
  }

  // Data access methods with validation
  async getUsers(): Promise<Types.User[]> {
    if (this.isLiveMode) {
      return this.fetchFromAPI('/users');
    }
    return this.mockData?.users || [];
  }

  async getEvents(): Promise<Types.Event[]> {
    if (this.isLiveMode) {
      return this.fetchFromAPI('/events');
    }
    return this.mockData?.events || [];
  }

  async getEventById(id: string): Promise<Types.Event | null> {
    const events = await this.getEvents();
    return events.find(e => e.id === id) || null;
  }

  async getTasks(): Promise<Types.Task[]> {
    if (this.isLiveMode) {
      return this.fetchFromAPI('/tasks');
    }
    return this.mockData?.tasks || [];
  }

  async getTasksByEventId(eventId: string): Promise<Types.Task[]> {
    const tasks = await this.getTasks();
    return tasks.filter(t => t.event_id === eventId);
  }

  async getWorkflows(): Promise<Types.Workflow[]> {
    if (this.isLiveMode) {
      return this.fetchFromAPI('/workflows');
    }
    return this.mockData?.workflows || [];
  }

  async getRoles(): Promise<Types.Role[]> {
    if (this.isLiveMode) {
      return this.fetchFromAPI('/roles');
    }
    return this.mockData?.roles || [];
  }

  async getNotifications(): Promise<Types.Notification[]> {
    if (this.isLiveMode) {
      return this.fetchFromAPI('/notifications');
    }
    return this.mockData?.notifications || [];
  }

  async getPermissions(): Promise<Types.Permission[]> {
    if (this.isLiveMode) {
      return this.fetchFromAPI('/permissions');
    }
    return this.mockData?.permissions || [];
  }

  async getAudit(): Promise<Types.Audit[]> {
    if (this.isLiveMode) {
      return this.fetchFromAPI('/audit');
    }
    return this.mockData?.audit || [];
  }

  // CRUD operations with validation
  async updateTask(id: string, updates: Partial<Types.Task>): Promise<Types.Task | null> {
    // Validate input
    const validated = Schemas.TaskSchema.partial().safeParse(updates);
    if (!validated.success) {
      console.error('Validation error:', validated.error);
      return null;
    }

    if (this.isLiveMode) {
      return this.putToAPI(`/tasks/${id}`, updates);
    }

    // Mock mode
    if (!this.mockData) return null;
    const task = this.mockData.tasks.find(t => t.id === id);
    if (!task) return null;

    Object.assign(task, validated.data);
    return task;
  }

  async createTask(data: Omit<Types.Task, 'id' | 'created_at' | 'updated_at'>): Promise<Types.Task | null> {
    if (this.isLiveMode) {
      return this.postToAPI('/tasks', data);
    }

    const task: Types.Task = {
      ...data,
      id: `task-${Date.now()}`,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    } as Types.Task;

    if (!this.mockData) return null;
    this.mockData.tasks.push(task);
    return task;
  }

  async deleteTask(id: string): Promise<boolean> {
    if (this.isLiveMode) {
      await this.deleteFromAPI(`/tasks/${id}`);
      return true;
    }

    if (!this.mockData) return false;
    this.mockData.tasks = this.mockData.tasks.filter(t => t.id !== id);
    return true;
  }

  async createEvent(data: z.infer<typeof Schemas.EventCreateSchema>): Promise<Types.Event | null> {
    const validated = Schemas.EventCreateSchema.safeParse(data);
    if (!validated.success) {
      console.error('Validation error:', validated.error);
      return null;
    }

    if (this.isLiveMode) {
      return this.postToAPI('/events', data);
    }

    const event: Types.Event = {
      ...data,
      id: `event-${Date.now()}`,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    } as Types.Event;

    if (!this.mockData) return null;
    this.mockData.events.push(event);
    return event;
  }

  async updateEvent(id: string, updates: Partial<Types.Event>): Promise<Types.Event | null> {
    const validated = Schemas.EventSchema.partial().safeParse(updates);
    if (!validated.success) {
      console.error('Validation error:', validated.error);
      return null;
    }

    if (this.isLiveMode) {
      return this.patchToAPI(`/events/${id}`, updates);
    }

    if (!this.mockData) return null;
    const event = this.mockData.events.find(e => e.id === id);
    if (!event) return null;
    Object.assign(event, validated.data);
    return event;
  }

  async deleteEvent(id: string): Promise<boolean> {
    if (this.isLiveMode) {
      await this.deleteFromAPI(`/events/${id}`);
      return true;
    }

    if (!this.mockData) return false;
    this.mockData.events = this.mockData.events.filter(e => e.id !== id);
    return true;
  }

  async createUser(data: Omit<Types.User, 'id' | 'created_at'>): Promise<Types.User | null> {
    if (this.isLiveMode) {
      return this.postToAPI('/users', data);
    }

    const user: Types.User = {
      ...data,
      id: `user-${Date.now()}`,
      created_at: new Date().toISOString(),
    } as Types.User;

    if (!this.mockData) return null;
    this.mockData.users.push(user);
    return user;
  }

  async updateUser(id: string, updates: Partial<Types.User>): Promise<Types.User | null> {
    if (this.isLiveMode) {
      return this.patchToAPI(`/users/${id}`, updates);
    }

    if (!this.mockData) return null;
    const user = this.mockData.users.find(u => u.id === id);
    if (!user) return null;
    Object.assign(user, updates);
    return user;
  }

  async deleteUser(id: string): Promise<boolean> {
    if (this.isLiveMode) {
      await this.deleteFromAPI(`/users/${id}`);
      return true;
    }

    if (!this.mockData) return false;
    this.mockData.users = this.mockData.users.filter(u => u.id !== id);
    return true;
  }

  async createRole(data: Omit<Types.Role, 'id'>): Promise<Types.Role | null> {
    if (this.isLiveMode) {
      return this.postToAPI('/roles', data);
    }

    const role: Types.Role = {
      ...data,
      id: `role-${Date.now()}`,
    } as Types.Role;

    if (!this.mockData) return null;
    this.mockData.roles.push(role);
    return role;
  }

  async updateRole(id: string, updates: Partial<Types.Role>): Promise<Types.Role | null> {
    if (this.isLiveMode) {
      return this.patchToAPI(`/roles/${id}`, updates);
    }

    if (!this.mockData) return null;
    const role = this.mockData.roles.find(r => r.id === id);
    if (!role) return null;
    Object.assign(role, updates);
    return role;
  }

  async deleteRole(id: string): Promise<boolean> {
    if (this.isLiveMode) {
      await this.deleteFromAPI(`/roles/${id}`);
      return true;
    }

    if (!this.mockData) return false;
    this.mockData.roles = this.mockData.roles.filter(r => r.id !== id);
    return true;
  }

  // API helpers (prepared for real backend)
  private async fetchFromAPI(endpoint: string): Promise<any> {
    try {
      const baseUrl = this.getApiBaseUrl();
      const headers: Record<string, string> = {
        'ngrok-skip-browser-warning': 'true',
      };
      const token = this.getAuthToken();
      if (token) {
        headers['Authorization'] = `Bearer ${token}`;
      }

      const response = await fetch(`${baseUrl}${endpoint}`, { headers });
      if (!response.ok) throw new Error(`API error: ${response.status}`);
      return response.json();
    } catch (error) {
      console.error('API call failed:', error);
      throw error;
    }
  }

  private async postToAPI(endpoint: string, data: any): Promise<any> {
    const baseUrl = this.getApiBaseUrl();
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      'ngrok-skip-browser-warning': 'true',
    };
    const token = this.getAuthToken();
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${baseUrl}${endpoint}`, {
      method: 'POST',
      headers,
      body: JSON.stringify(data),
    });
    return response.json();
  }

  private async patchToAPI(endpoint: string, data: any): Promise<any> {
    const baseUrl = this.getApiBaseUrl();
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      'ngrok-skip-browser-warning': 'true',
    };
    const token = this.getAuthToken();
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${baseUrl}${endpoint}`, {
      method: 'PATCH',
      headers,
      body: JSON.stringify(data),
    });
    return response.json();
  }

  private async putToAPI(endpoint: string, data: any): Promise<any> {
    const baseUrl = this.getApiBaseUrl();
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      'ngrok-skip-browser-warning': 'true',
    };
    const token = this.getAuthToken();
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${baseUrl}${endpoint}`, {
      method: 'PUT',
      headers,
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error(`API error: ${response.status}`);
    return response.json();
  }

  private async deleteFromAPI(endpoint: string): Promise<any> {
    const baseUrl = this.getApiBaseUrl();
    const headers: Record<string, string> = {
      'ngrok-skip-browser-warning': 'true',
    };
    const token = this.getAuthToken();
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${baseUrl}${endpoint}`, {
      method: 'DELETE',
      headers,
    });
    if (!response.ok && response.status !== 204) throw new Error(`API error: ${response.status}`);
    return response.status === 204 ? null : response.json();
  }

  private getApiBaseUrl(): string {
    if (typeof window !== 'undefined') {
      const customEndpoint = localStorage.getItem('naitik_api_endpoint');
      if (customEndpoint) return customEndpoint;
    }
    return 'http://localhost:8003/api';
  }

  private getAuthToken(): string {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('naitik_auth_token') || '';
    }
    return '';
  }
}

// Singleton instance
let dataServiceInstance: DataService | null = null;

export function getDataService(): DataService {
  if (!dataServiceInstance) {
    dataServiceInstance = new DataService();
  }
  return dataServiceInstance;
}
