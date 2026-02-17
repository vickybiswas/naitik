# Naitik Event Management

A production-ready event workflow management platform built with Next.js 16, featuring DAG-based task dependencies, role-based access control (RBAC), and comprehensive audit trails.

## Key Features

- **DAG-Based Workflows**: Define complex task dependencies as Directed Acyclic Graphs with automatic task sequencing
- **Kanban Board**: Drag-and-drop task management with visual status tracking
- **Role-Based Access Control (RBAC)**: Granular permissions system with global and event-level scopes
- **Complete Audit Trail**: Immutable activity logs tracking all system actions
- **Workflow Templates**: Reusable templates for consistent event processes
- **Real-time Notifications**: Instant alerts for task assignments and status changes
- **Client-Side Only**: No backend required - fully functional demo with in-memory data

## Architecture

### Data Layer (Critical: Source of Truth)

The entire application is built on a **single source of truth** principle:

```
public/data/openapi.json (Schema Definition)
    ↓
lib/data/types.ts (TypeScript Types - Generated from Schema)
    ↓
lib/data/schemas.ts (Zod Schemas - Runtime Validation)
    ↓
lib/data/mockDataGenerator.ts (Deterministic Mock Data)
    ↓
lib/data/dataStore.ts (Zustand Store - Application State)
    ↓
Components (Type-Safe UI Layer)
```

**ZERO Drift Guarantee**:
- OpenAPI schema defines all object structures
- TypeScript generation ensures compile-time type safety
- Zod validation ensures runtime safety
- Mock data strictly matches schema types
- All store mutations validated before state updates

### Core Files

```
Naitik Event Management/
├── public/data/
│   └── openapi.json                    # Single source of truth - API schema
├── lib/data/
│   ├── types.ts                        # Generated TypeScript types
│   ├── schemas.ts                      # Zod schemas for validation
│   ├── mockDataGenerator.ts            # Deterministic mock data
│   └── dataStore.ts                    # Zustand store (all CRUD operations)
├── lib/auth/
│   └── authContext.tsx                 # Authentication context
├── app/
│   ├── page.tsx                        # Landing page
│   ├── login/page.tsx                  # Login/user selection
│   ├── dashboard/
│   │   ├── layout.tsx                  # Dashboard layout
│   │   ├── page.tsx                    # Dashboard overview
│   │   ├── board/page.tsx              # Kanban board
│   │   ├── events/page.tsx             # Event management
│   │   └── admin/
│   │       ├── page.tsx                # Admin dashboard
│   │       ├── audit/page.tsx          # Audit trail
│   │       └── workflows/page.tsx      # Workflow templates
│   └── globals.css                     # Theme and styling
├── components/
│   ├── dashboard/
│   │   ├── DashboardNav.tsx            # Top navigation
│   │   └── DashboardSidebar.tsx        # Sidebar navigation
│   ├── kanban/
│   │   ├── TaskCard.tsx                # Task card component
│   │   └── TaskDialog.tsx              # Task detail dialog
│   └── ui/                             # shadcn/ui components
└── package.json                        # Dependencies
```

## Technology Stack

- **Next.js 16**: React framework with App Router
- **React 19.2**: Modern UI framework
- **Zustand 5**: State management with subscriptions
- **Zod**: TypeScript-first schema validation
- **shadcn/ui**: High-quality UI component library
- **Tailwind CSS v4**: Utility-first styling
- **Faker.js**: Deterministic mock data generation
- **Lucide React**: Icon library

## Data Model

### Core Objects

#### User
```typescript
{
  id: string;
  email: string;
  name: string;
  role_id: string;
  created_at: ISO8601;
}
```

#### Role
```typescript
{
  id: string;
  name: string;
  access_level: "global" | "event" | "view-only";
  permissions: string[]; // Permission IDs
}
```

#### Event
```typescript
{
  id: string;
  name: string;
  description?: string;
  status: "planning" | "in-progress" | "completed" | "cancelled";
  workflow_id: string;
  created_by: string;
  created_at: ISO8601;
}
```

#### Task
```typescript
{
  id: string;
  event_id: string;
  name: string;
  description?: string;
  status: "pending" | "in-progress" | "on-hold" | "completed" | "cancelled";
  assigned_user_id: string;
  role_id: string;
  priority?: "low" | "medium" | "high" | "critical";
  dependencies: string[]; // Task IDs
  remarks?: string;
  created_at: ISO8601;
  updated_at?: ISO8601;
}
```

#### Workflow
```typescript
{
  id: string;
  name: string;
  template_id?: string;
  is_template: boolean;
  dag_definition: {
    nodes: Array<{ id: string; task_name: string }>;
    edges: Array<{ from: string; to: string }>;
  };
  created_by: string;
  created_at: ISO8601;
}
```

#### Audit
```typescript
{
  id: string;
  task_id: string;
  action: "created" | "status_changed" | "assigned" | "comment_added" | "deleted";
  user_id: string;
  old_value?: string;
  new_value?: string;
  remarks?: string;
  timestamp: ISO8601;
}
```

#### Notification
```typescript
{
  id: string;
  type: "task_assigned" | "task_completed" | "status_changed" | "dependency_ready" | "urgent_update";
  task_id?: string;
  user_id: string;
  title: string;
  message: string;
  read: boolean;
  created_at: ISO8601;
}
```

## Demo Users

The application includes pre-configured demo users with different roles:

1. **Alice Johnson** (alice@naitik.com)
   - Role: Event Manager
   - Access: Event-level
   - Permissions: Create/edit/delete tasks, view audit trails

2. **Bob Smith** (bob@naitik.com)
   - Role: Event Coordinator
   - Access: Event-level
   - Permissions: Create/edit tasks, view audit trails

3. **Charlie Brown** (charlie@naitik.com)
   - Role: Task Executor
   - Access: Event-level
   - Permissions: Read/update tasks, view audit trails

4. **Diana Prince** (diana@naitik.com)
   - Role: Administrator
   - Access: Global
   - Permissions: Full system access, user/role management

5. **Evan Davis** (evan@naitik.com)
   - Role: Viewer
   - Access: View-only
   - Permissions: Read tasks and events only

## Getting Started

### Installation

```bash
# Clone or download the project
cd naitik-event-management

# Install dependencies
npm install
# or
pnpm install
```

### Running Locally

```bash
npm run dev
```

The application will be available at `http://localhost:3000`

### Build for Production

```bash
npm run build
npm start
```

## Features & Usage

### Landing Page
- Comprehensive overview of Naitik capabilities
- Call-to-action buttons to launch dashboard
- Feature highlights and benefits

### Authentication
- Demo login page with user selection
- No actual authentication (client-side simulation)
- Role-based dashboard redirects

### Dashboard Overview
- Personal task statistics
- Recent tasks assigned to user
- Active events summary
- Quick links to important features

### Kanban Board
- Multi-column task management
- Visual status tracking
- Task filtering by event
- Dependency blocking indicators
- Click-to-edit task details

### Task Management
- Task status transitions with validation
- Dependency enforcement (can't complete blocked tasks)
- Remarks for status updates
- Activity audit trail per task
- Task reassignment

### Event Management
- Browse all events by status
- Task overview per event
- Progress tracking (pending/in-progress/completed)
- Event status management

### Admin Dashboard (Global Access Only)
- System-wide user and role management
- Role-based permission configuration
- Workflow template management
- Complete audit trail access
- System statistics

### Audit Trail
- Immutable activity log
- Searchable and sortable entries
- Action categorization
- User attribution
- Change history with old/new values

## State Management

### Zustand Store (`lib/data/dataStore.ts`)

All application state is managed through a single Zustand store with:

- **Subscriptions**: Efficient re-renders only on relevant state changes
- **Validation**: Every mutation validated against Zod schemas
- **RBAC**: Permission checks before returning sensitive data
- **Audit Tracking**: Automatic logging of all mutations
- **Deterministic**: Seeded mock data ensures consistent demos

### Key Store Methods

```typescript
// Initialization
initialize()              // Load mock data

// User Management
setCurrentUser(userId)   // Switch user
getCurrentUser()         // Get current user

// Task Operations
updateTaskStatus(taskId, status, remarks?, userId?)
assignTask(taskId, userId, remarks?)
updateTask(taskId, updates)
getTasksByEventId(eventId)
getTasksByUserId(userId)
getTasksByStatus(status)

// Dependencies
getTaskDependencies(taskId)
areTaskDependenciesComplete(taskId)

// RBAC
hasPermission(userId, resource, action)
getUserRole(userId)

// Notifications
markNotificationAsRead(notificationId)
getUnreadNotifications(userId)
addNotification(notification)

// Audit
getAuditTrail(taskId)
addAuditEntry(entry)
```

## Design System

### Colors
- **Primary**: Indigo (RGB 263°) - Main actions and highlights
- **Secondary**: Sky Blue (RGB 240°) - Supporting elements
- **Accent**: Violet (RGB 290°) - Special emphasis
- **Background**: Cool gray (oklch 0.98)
- **Foreground**: Near black (oklch 0.18)

### Typography
- **Sans**: Geist font family
- **Mono**: Geist Mono for code

### Spacing & Radius
- Uses Tailwind spacing scale (4px, 8px, 16px, etc.)
- Border radius: 10px (0.625rem)

## Production Readiness

- **Type Safety**: Full TypeScript with generated types from schema
- **Data Validation**: Zod schemas validate all mutations
- **Error Handling**: Try-catch blocks and user-friendly error messages
- **Accessibility**: Semantic HTML, ARIA attributes, keyboard navigation
- **Performance**: Memoization, efficient re-renders, lazy loading
- **Code Organization**: Clear separation of concerns, modular components
- **Documentation**: Comprehensive comments and README

## What's NOT Included

- Backend API (fully client-side)
- Database persistence (in-memory only)
- Real authentication (demo users only)
- Email notifications
- WebSocket real-time updates
- Mobile-optimized layout (responsive but desktop-first)

## Future Enhancements

To convert this to a production system:

1. **Backend Integration**: Replace mock data with API calls
2. **Database**: Add PostgreSQL/MongoDB with proper schema migrations
3. **Real Auth**: Implement OAuth2 or traditional authentication
4. **Real-time Updates**: Add WebSocket support for live notifications
5. **File Storage**: Integrate Vercel Blob or S3 for attachments
6. **Email**: Set up Resend or SendGrid for notifications
7. **Advanced Permissions**: Add time-based and conditional permissions
8. **Workflow Builder UI**: Visual DAG editor instead of static templates

## License

MIT

## Contact & Support

Built as a comprehensive demonstration of event workflow management best practices.
