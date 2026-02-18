# Naitik Event Management - Technical PRD

### TL;DR

Naitik Event Management is an event workflow management system designed to streamline planning and execution for complex events—like Indian marriages and birthdays—using RBAC, DAG-driven workflow templates, granular task orchestration, and clearly-defined state machine logic. The system emphasizes robust event-level and global access controls, automatic notifications, and intelligent task assignment to prevent miscoordination and ensure clear accountability among owners, coordinators, and vendors.

---

## Goals

### Business Goals

* **Increase event management efficiency** by automating repetitive coordination and dependency sequencing.

* **Significantly reduce vendor miscommunication** via clear task visibility and professional accountability.

* **Achieve workflow template reusability** so events of similar types benefit from process consistency.

* **Automate over 90% of task orchestration** with DAG-driven triggers for complex workflows.

* **Ensure the system can handle 100+ concurrent events** without performance issues.

### User Goals

* **Unified control center** for role- and access-level-specific task tracking.

* **Workflow safety nets**: Eliminate missed steps and enforce sequential progress.

* **Seamless handoffs**: Ensure assignment/reassignment is transparent, controlled, and documented.

* **Targeted communication**: Limit user visibility to relevant tasks, with timely updates on every significant event change.

* **Automated enablement**: Remove the need for manual checks by activating tasks only when ready.

### Non-Goals

* Integration with external payment/invoicing.

* Non-inapp notification channels.

* Mid-event workflow editing after the event is created.

---

## User Stories

### Event Owner/Planner

* As an Event Owner, I want to create a new event using a predefined workflow, so that all steps are tracked and follow best practices.

* As an Event Owner, I want to assign event-specific roles to users, so that task responsibilities are set up accurately.

* As an Event Owner, I want end-to-end visibility on all my event's tasks and blockers, so that I remain in control throughout.

* As an Event Owner, I want in-app notifications for blockers or critical task state changes, so urgent intervention is possible.

* As an Event Owner, I want to view only tasks for my events/roles, to avoid unnecessary noise.

* As an Event Owner, I want historical traceability for completed work, so responsibility is always clear.

### Event Coordinator/Vendor Manager

* As a Coordinator, I want my dashboard focused only on eligible and in-progress tasks, so I can act quickly.

* As a Coordinator, I want to move tasks to WIP when I pick them, BLOCKED if there's a hold, VALIDATE when ready for review, and DONE when finished, so workflow discipline is maintained.

* As a Coordinator, I want to record a reason (remark) for every assignment/reassignment or state change, to ensure proper audit.

* As a Coordinator, I want instant notifications for task updates and enablement, so I never miss action on my responsibilities.

* As a Coordinator, I want to see steps before/after mine in the workflow, so I always have context and continuity.

### Global Admin

* As a Global Admin, I want to define workflow templates as DAGs, so all events follow proven, structured processes.

* As a Global Admin, I want to create roles and set discrete permission matrices, so data/function access is tightly governed.

* As a Global Admin, I want to control all assignments/reassignments in any non-DONE state, with required remarks, so I can manage exceptions and unblock progress.

* As a Global Admin, I want universal access and oversight of tasks, users, events, and roles.

* As a Global Admin, I want to curate and maintain a workflow template library, so event setup is quick and standardized.

### Event-level User

* As an Event-level User, I want my view limited to assigned events and roles/tasks, so I have clarity on my required contributions.

* As an Event-level User, I want to be alerted as soon as tasks become available due to dependency unlocking.

* As an Event-level User, I want real-time task board updates, so I never need to manually refresh or poll for changes.

* As an Event-level User, I want tasks in TODO state to be accessible only when dependencies are resolved, so correct sequencing is forced.

---

## Functional Requirements

* **Task Management**

  * The system must allow users to create, read, update, and delete tasks, within their permission scope and event assignment.

  * Assignment and reassignment of tasks should always require an accompanying remark, and no more than one user can be assigned per task at a time (except in TODO, which may remain unassigned).

  * Only allow state transitions as per the defined state machine, and enforce role and permission checks at each transition.

* **Workflow & DAG Engine**

  * Workflow templates must be expressed as directed acyclic graphs (DAGs), mapping tasks, dependencies, and roles.

  * Task visibility must follow role assignment logic, exposing tasks where the user matches either the current, previous, or next step's role in the DAG.

  * Tasks should become ready (auto-enabled) only when all dependencies complete (reach DONE).

  * The system must prevent starting any task prior to the completion of all upstream dependencies.

* **RBAC System**

  * Admins should be able to define roles with any combination of CRUD permissions for each function in the system.

  * Each user may be assigned multiple roles and multiple access levels (Global/Event), and the system must union permissions accordingly.

  * Permission and access checks must be enforced on all front-end and back-end interactions.

* **Automated Functions**

  * If a task is eligible for only one user (given assigned role and event), auto-assign that user. Otherwise, task remains unassigned and eligible users are notified.

  * When all dependencies for a workflow task are met, the system must add that task to the TODO list and trigger a notification for eligible users.

  * All updates relevant to a user—including assignment, status change, new-task enablement, and blocks—must trigger in-app notifications.

* **Admin Functions**

  * Admins must have complete authority to manage workflow DAG templates, roles, user assignments, and permission matrices.

  * Admins should be able to see and act on tasks globally or per event, and override assignments in all non-DONE states.

  * Changes to workflow templates should be blocked if a circular dependency is detected.

* **Kanban & Task Visibility**

  * The task board must only display tasks matching the current user’s assigned roles, or where the previous/next task in the DAG matches their role.

  * Unassigned tasks in TODO must only display to eligible roles.

  * Admins have broadest visibility according to their scope (Global/Event).

* **Access Level Management**

  * All permission and function checks must be filtered by Global vs. Event context at every layer.

---

## User Experience Direction

* The system should guide users through login, determining their access level (Global or Event) and display only relevant data and functionality post-authentication.

* On first access, consider providing onboarding or tooltips to educate users on Kanban usage, role-based visibility, and assignment norms.

* Task boards should update in real time to reflect current state, assignment, and available actions.

* Assignment, reassignment, and state update flows must enforce required remarks and permission logic before processing.

* All in-app notifications should be prominent, actionable, and context-specific.

* UI presentation should clearly distinguish between the various task states (TODO, WIP, BLOCKED, VALIDATE, DONE) and limit users only to valid state transitions per the explicit workflow.

* When a task is BLOCKED, the system must make clear which upstream action or dependency is at issue and whom to contact or notify.

* An audit/history view should be provided for each task (assignment, state change, and all remarks).

---

## Narrative

A typical event, such as a traditional Indian wedding, comprises over 30 complex, interdependent tasks with many vendors and internal stakeholders. Historically, details are often lost or tasks overlooked, leading to confusion or mishaps. With Naitik Event Management, the event owner defines the workflow from a prebuilt template and assigns roles. Every coordinator sees only the tasks they are meant to handle, and is clearly alerted as their dependencies get resolved. When unexpected blockers occur, required remarks and reassignment flows ensure no detail is missed, and real-time notification guarantees quick course correction.

The result: High confidence, total accountability, and a seamless event execution experience.

---

## Success Metrics

### User-Centric

* Percentage of tasks completed on time per event

* Time taken from event creation to completion

* Active user engagement (e.g., logins, session count, notifications read)

* Promptness of responses to task and assignment notifications

### Business

* Number of events planned and executed monthly/quarterly

* Workflow template reuse/adaptability across events

* Measured reduction in manual chasing/follow-up tasks after implementation (via user feedback/surveys)

* Frequency and resolution speed of admin-initiated task interventions

### Technical

* Workflow and DAG operations must be fast and reliable, enabling sub-second Kanban refreshes and notification delivery.

* Permission checks and data fetches should not introduce visible latency.

* System reliability and redundancy must support near-constant uptime during peak event periods.

### Audit/Tracking

* The system must log all task assignment, state change, workflow start, notification events, role creation/updates, and user sessions for auditability and continuous improvement.

---

## Technical Directions

### Business Logic & Engine Layer

* The system must implement a robust engine to enforce DAG task dependencies, ensuring that no task can move forward until all inputs are DONE.

* State machine mechanisms should validate that only allowed transitions occur, with proper permissions and required remarks enforced.

* All RBAC checks must combine role-based permission matrices with access level context, Unioning all roles per user assignment.

* Notification delivery should be handled as a background/asynchronous process to maintain UI responsiveness.

* Per-event and cross-event data isolation should be strictly ensured; data and audit logs must reflect this principle.

### Flexibility for Implementation

* While the above requirements are strict in terms of permissions, state, task visibility, and automation, the architecture, storage, API definition, and UI framework selections are left to engineering and design teams.

* Engineers should design interfaces and models that best fit the required relationships, cardinalities, and access patterns—ensuring future extensibility and security.

* Consider optimizing for bulk actions where sensible (e.g., batch task update triggers after mass state change).

* UI/UX designers are expected to create intuitive, self-guiding interactions that minimize training time and maximize error prevention, within the constraints of required visibility, assignment, and remark enforcement.

---

## Admin and Workflow Template Directions

* The system must enable admins to define workflow templates for common event types, expressing tasks, dependencies, and assigned roles as a DAG.

* Workflow templates should be locked and immutable as soon as an event begins, maintaining process discipline.

* The system should actively prevent circular dependencies at time of workflow creation or edit.

* Admins must have mechanisms to override, reassign, and troubleshoot task assignments and dependencies whenever required (except in terminal DONE state).

---

## Task Visibility & Assignment Outcomes

* Only users with roles on a task or adjacent steps (per DAG) should ever see those tasks on their Kanban, with the exception of universal admin access.

* Assignment and reassignment must always capture a justification/remark for historical tracking.

* Only one user can own a task outside the TODO state, guaranteeing single-point accountability, while eligible users can "pick up" unassigned TODO tasks.

* All users must receive timely, in-app notifications for any state change, assignment, or dependency unlock relevant to their responsibilities.

---

## Acceptance Criteria

**RBAC**

* Admins can define and manage role permission matrices (CRUD per system function).

* Users with multiple roles aggregate permissions; all role and event access checks must be properly enforced.

**State Machine**

* Tasks cannot skip or repeat state transitions outside the defined flow; remarks are enforced wherever required by business logic.

* No further transitions once a task reaches DONE.

**Task Visibility**

* Only authorized users (as determined by role, event, and adjacent task logic) can see and act upon tasks, apart from admin overrides.

**Workflow/DAG Logic**

* Tasks must only become enabled or actionable when all dependencies are DONE.

* System blocks circular dependencies in workflow templates and during event configuration.

* Tasks unassigned in TODO are only visible/pickable to eligible roles.

**Assignment/Auto Functions**

* All assignments/reassignments require remarks.

* Auto-assign logic must be implemented where possible; otherwise eligible users are informed.

* Next steps appear in TODO as soon as dependencies complete, and users are notified.

**Admin**

* Admins operate with the broadest permissible scope for visibility and intervention, respecting event scoping.

* All manual and automatic actions must be logged for audit.

---

## Reference Workflow Templates

The following workflow templates serve as reference implementations for the DAG engine. These demonstrate complex dependency chains, role assignments, and the expected behavior of task enablement based on completion of upstream dependencies.

### Indian Marriage Workflow (Planning → Vidaai)

**Key Characteristics:**

* 33 tasks with complex multi-dependency patterns

* Multiple parallel workstreams (vendor booking, guest management, execution)

* Critical path through venue → vendors → coordination → execution

* Roles should include: Event Owner, Venue Coordinator, Vendor Manager, Decor Coordinator, Guest Relations, Execution Lead

### Birthday Workflow (Plan → Invite → Photobooth → Return Gifts)

**Key Characteristics:**

* 24 tasks with clear sequential phases (planning → invitation → setup → execution → wrap-up)

* Simpler dependency chains than marriage workflow

* Clear convergence point at task 17 (Setup) before execution phase

* Roles should include: Event Planner, Theme Coordinator, Food/Catering Manager, Entertainment Coordinator, Logistics Manager

**Implementation Notes for Both Workflows:**

* Tasks should be auto-created in TODO state only when all dependencies reach DONE

* Multiple dependencies require ALL to complete before task becomes available

* Role assignments per task determine visibility on Kanban per user

* Consider edge cases: what happens if a critical path task is BLOCKED? How does notification cascade?

---

## Testing Directions

The testing team should focus validation efforts on the core business logic constraints, permission boundaries, state machine integrity, and DAG execution correctness. Testing should validate that the system enforces all requirements without prescribing specific test frameworks, tools, or automation approaches.

### Critical Testing Areas

**State Machine Validation**

* Verify that tasks can only transition through allowed paths: TODO → WIP ↔ BLOCKED ↔ VALIDATE → DONE

* Ensure no state can be skipped or reversed outside defined bidirectional transitions

* Validate that DONE is terminal—no transitions out are possible

* Confirm mandatory remarks are enforced on assignment, reassignment, and BLOCKED transitions

* Test edge cases: rapid state changes, concurrent updates, permission changes mid-transition

**RBAC & Permission Enforcement**

* Validate that role permission matrices correctly control function access (CRUD per function)

* Test permission union logic when users have multiple roles assigned

* Ensure access level (Global vs Event) correctly filters data and function visibility

* Verify that permission checks occur at every interaction point (UI and backend)

* Test scenarios where user loses role/access mid-session

* Validate admin override capabilities and their logging

**DAG Dependency Logic**

* Confirm tasks only become available (auto-enabled to TODO) when ALL dependencies reach DONE

* Test complex multi-dependency scenarios (e.g., Indian Marriage task 22 depends on tasks 3, 5, 6, 7, 8, 9)

* Verify that incomplete dependencies block task progression to WIP

* Validate circular dependency detection prevents invalid workflow creation

* Test parallel task execution and convergence points (e.g., Birthday task 17)

* Ensure DAG traversal performs correctly after any task state update

**Task Visibility Logic**

* Verify users only see tasks matching their assigned roles OR previous/next task roles in DAG

* Test that unassigned tasks in TODO are visible only to eligible roles

* Validate that once assigned, tasks remain visible to assigned user regardless of role

* Confirm admin visibility respects access level (Global sees all; Event-level sees assigned events only)

* Test edge cases: tasks with no previous/next steps, orphaned tasks, newly created tasks

**Assignment & Reassignment**

* Ensure only one user can be assigned per task (except unassigned in TODO)

* Validate mandatory remark capture on all assignment/reassignment operations

* Test admin reassignment capabilities across all non-DONE states

* Verify that users can pick up multiple tasks but each task has single ownership

* Test auto-assign logic for single-eligible-user scenarios

* Validate assignment state when users are removed from events or roles

**Auto Functions & Notifications**

* Verify auto-task creation when dependencies complete

* Test auto-assign logic for single-role-single-user scenarios

* Validate in-app notification triggers: assignment, state change, new task enabled, BLOCKED state

* Ensure notifications are delivered to correct users based on role and dependency relationships

* Test notification delivery timing and reliability under load

* Verify notification read/unread state tracking

**Workflow Template Management**

* Test workflow template creation with valid DAG structures

* Verify circular dependency detection blocks invalid templates

* Confirm workflow immutability once event is created and tasks begin

* Test role assignment per task within workflow templates

* Validate workflow template library management (activate/deactivate)

**Event & Access Management**

* Verify event creation locks workflow template to event

* Test Global vs Event access level filtering throughout the system

* Validate user assignment to events and role propagation

* Ensure event data isolation (no cross-event data leakage)

* Test event owner capabilities vs coordinator vs admin

**Audit & Data Integrity**

* Verify all state changes, assignments, and remarks are logged with timestamps

* Test audit trail completeness and immutability

* Validate remark history per task is accurate and complete

* Ensure system maintains data consistency under concurrent operations

* Test rollback scenarios and error recovery

**Performance & Scale Validation**

* Test system behavior with 100+ concurrent events

* Validate Kanban real-time update performance

* Ensure permission checks complete without noticeable latency

* Test DAG traversal performance on complex workflows (33+ tasks, multiple dependencies)

* Validate notification delivery at scale

**Integration Testing Focus**

* Test complete user journeys across personas (Event Owner creates event → Coordinator picks tasks → Admin intervenes)

* Validate end-to-end workflow execution (e.g., complete Birthday workflow from task 1 to 24)

* Test cross-functional scenarios: permission + state + visibility + notification working together

* Verify error handling and user feedback for constraint violations

**What Testing Should NOT Prescribe**

* Specific test frameworks, tools, or automation platforms

* Exact test case counts or coverage percentages

* Test environment architecture or deployment strategies

* Specific testing methodologies (unit vs integration vs E2E ratios)

The testing approach should be determined by the QA team based on their expertise, available tools, and risk assessment, while ensuring comprehensive validation of all business logic constraints and acceptance criteria defined in this PRD.

---

## Implementation Considerations

* Let architectural decisions, API contract definitions, UI frameworks, and database schemas be determined by the respective engineering and design teams, so long as they adhere to the above business logic, enforced constraints, and functional requirements.

* Ensure extensibility for future API integrations and external notification channels, but focus only on in-app notification in v1.

* Apply industry best practices in reliability, auditability, and efficiency without mandating any particular technical stack or interface design.

---