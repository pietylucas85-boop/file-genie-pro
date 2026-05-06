# EVE Nexus Phase 5: Advanced Workflows & Multi-User Support ✅ IN PROGRESS

## What Phase 5 Adds

**Task chaining, workflow dependency management, and multi-user task queuing.**

```
User A: [Task 1] → [Task 2] → [Task 3]  (parallel execution within layers)
        [Task 1 done]
           ↓
        [Task 2 ready, Task 4 ready]
           ↓
        [Execute in parallel]

User B: [Task A] → [Task B]
        [Queued, waiting for User A slot]
```

## New Components

### 1. Workflow Engine (`core/workflow.py`)

**Manages task chains with dependencies:**

```python
from core.workflow import WorkflowOrchestrator, WorkflowTask, TaskStatus

orchestrator = WorkflowOrchestrator()

# Create a workflow
workflow = orchestrator.create_workflow(
    workflow_id="auth-refactor",
    name="Authentication System Refactor",
    description="Multi-step refactor of auth layer"
)

# Add tasks with dependencies
task1 = WorkflowTask(
    task_id="design-schema",
    command="Design new auth schema and data models",
    department="engineering"
)

task2 = WorkflowTask(
    task_id="implement-backend",
    command="Implement new backend authentication service",
    department="engineering",
    depends_on=["design-schema"]
)

task3 = WorkflowTask(
    task_id="update-frontend",
    command="Update frontend to use new auth",
    department="engineering",
    depends_on=["implement-backend"]
)

task4 = WorkflowTask(
    task_id="run-tests",
    command="Run comprehensive test suite",
    department="qa",
    depends_on=["implement-backend", "update-frontend"]
)

orchestrator.add_task_to_workflow("auth-refactor", task1)
orchestrator.add_task_to_workflow("auth-refactor", task2)
orchestrator.add_task_to_workflow("auth-refactor", task3)
orchestrator.add_task_to_workflow("auth-refactor", task4)

# Validate for circular dependencies
valid, errors = orchestrator.validate_workflow("auth-refactor")

# Get execution plan (parallel layers)
execution_order = orchestrator.get_execution_plan("auth-refactor")
# Returns: [["design-schema"], ["implement-backend"], ["update-frontend", "run-tests"]]
```

**Features:**
- Task dependency tracking (task A must complete before task B starts)
- Automatic execution plan generation
- Circular dependency detection
- Parallel execution within layers
- Task status tracking (pending, ready, executing, complete, failed)
- Retry logic with configurable max retries
- Per-task timeouts and cost budgets
- Workflow persistence to disk

### 2. Task Queue System (`core/task_queue.py`)

**Multi-user task queuing with priority:**

```python
from core.task_queue import TaskQueue, QueuePriority

queue = TaskQueue()

# User A enqueues tasks
task1 = queue.enqueue_task(
    user_id="alice",
    voice_command="Engineering, refactor authentication",
    workflow_id="auth-refactor",
    priority=QueuePriority.HIGH
)

task2 = queue.enqueue_task(
    user_id="alice",
    voice_command="Finance, generate budget report",
    priority=QueuePriority.NORMAL
)

# User B enqueues task
task3 = queue.enqueue_task(
    user_id="bob",
    voice_command="Sales, create proposal for Acme",
    priority=QueuePriority.URGENT
)

# Get next task for a user
next_task = queue.dequeue_task("alice")

# Mark task as started
queue.start_task(task1.task_id)

# Mark as complete
queue.complete_task(
    task_id=task1.task_id,
    result={"status": "success", "output": "..."},
    execution_time_seconds=45.2
)

# Get user queue status
stats = queue.get_queue_stats("alice")
# Returns: {
#   "user_id": "alice",
#   "queued_count": 1,
#   "executing_count": 0,
#   "completed_count": 1,
#   "failed_count": 0,
#   "total_tasks": 2,
#   "total_execution_time": 45.2
# }

# Get user history
history = queue.get_user_history("alice")
```

**Features:**
- Per-user task queues
- Priority levels (LOW, NORMAL, HIGH, URGENT)
- FIFO within same priority
- Task status tracking (queued, executing, complete, failed)
- Execution time tracking
- User history (all tasks ever submitted)
- Persistent storage to disk
- Queue statistics and analytics

### 3. Workflow & Queue CLI (`core/workflow_cli.py`)

```bash
# Workflow commands
python -m core.workflow_cli create-workflow auth-refactor \
  --name "Authentication Refactor" \
  --description "Multi-step auth system upgrade"

python -m core.workflow_cli add-task auth-refactor design-schema \
  --command "Design new auth schema" \
  --department engineering

python -m core.workflow_cli add-task auth-refactor implement-backend \
  --command "Implement backend service" \
  --department engineering \
  --depends-on design-schema

python -m core.workflow_cli validate auth-refactor

python -m core.workflow_cli show-workflow auth-refactor
# Shows:
# WORKFLOW: Authentication Refactor
# Status: pending
# Tasks (3):
#   [pending] design-schema: Design new auth schema
#   [pending] implement-backend: Implement backend service <- design-schema
#   [pending] update-frontend: Update frontend <- implement-backend
#
# Execution Plan (parallel layers):
#   Layer 1: design-schema
#   Layer 2: implement-backend
#   Layer 3: update-frontend

# Queue commands
python -m core.workflow_cli enqueue alice \
  --command "Engineering, refactor authentication" \
  --workflow auth-refactor \
  --priority high

python -m core.workflow_cli show-queue alice
# Shows alice's task queue with status, priority, and position

python -m core.workflow_cli history alice
# Shows alice's task history with execution times

python -m core.workflow_cli queue-stats alice
# Shows alice's queue statistics

python -m core.workflow_cli queue-stats
# Shows all users' queue statistics
```

## Workflow Execution Flow

### Parallel Layer Execution

```
Workflow: auth-refactor

Layer 1 (can run now):
  ├── design-schema [EXECUTING]
  └── (1 task, estimated 30s)

Layer 2 (waits for Layer 1):
  ├── implement-backend [PENDING, depends on design-schema]
  └── (1 task, estimated 120s)

Layer 3 (waits for Layers 1 & 2):
  ├── update-frontend [PENDING, depends on implement-backend]
  ├── run-tests [PENDING, depends on implement-backend, update-frontend]
  └── (2 tasks, can run in parallel, estimated 60s each)

Total estimated time: 30s + 120s + 60s = 210 seconds (3.5 minutes)
If sequential: 30s + 120s + 60s + 60s = 270 seconds
Parallel saves 60s = 22% faster
```

## Multi-User Task Queuing

### Scenario: 3 Users, 5 Tasks

```
CURRENT STATE:

alice's queue (3 tasks):
  1. [QUEUED] "Engineering, refactor auth" (PRIORITY: HIGH)
  2. [QUEUED] "Finance, forecast Q3" (PRIORITY: NORMAL)
  3. [QUEUED] "HR, hire engineers" (PRIORITY: NORMAL)

bob's queue (2 tasks):
  1. [QUEUED] "Sales, Acme proposal" (PRIORITY: URGENT)
  2. [QUEUED] "Engineering, bug fix" (PRIORITY: HIGH)

charlie's queue (0 tasks):
  (empty)

EXECUTION ORDER (global priority):
  1. bob → "Sales, Acme proposal" [URGENT]
  2. alice → "Engineering, refactor auth" [HIGH]
  3. bob → "Engineering, bug fix" [HIGH]
  4. alice → "Finance, forecast Q3" [NORMAL]
  5. alice → "HR, hire engineers" [NORMAL]

ALTERNATE (round-robin per user):
  1. alice → task (PRIORITY: HIGH)
  2. bob → task (PRIORITY: URGENT)
  3. charlie → no task
  4. alice → task (PRIORITY: NORMAL)
  5. bob → task (PRIORITY: HIGH)
  ...
```

## Data Persistence

### Workflows
- Location: `./workflows/{workflow_id}.json`
- Contains: All tasks, dependencies, execution order, status
- Auto-loaded on orchestrator startup
- Example:
```json
{
  "workflow_id": "auth-refactor",
  "name": "Authentication Refactor",
  "description": "...",
  "created_at": "2024-01-01T12:00:00",
  "status": "pending",
  "total_cost": 0.0,
  "tasks": {
    "design-schema": {
      "task_id": "design-schema",
      "command": "...",
      "department": "engineering",
      "depends_on": [],
      "status": "pending"
    },
    "implement-backend": {
      "task_id": "implement-backend",
      "command": "...",
      "department": "engineering",
      "depends_on": ["design-schema"],
      "status": "pending"
    }
  }
}
```

### Task Queues
- Location: `./task_queue/{task_id}.json` + `index.json`
- Contains: All user tasks, execution status, history
- Auto-loaded on queue startup
- Example:
```json
{
  "task_id": "task-abc123",
  "user_id": "alice",
  "voice_command": "Engineering, refactor authentication",
  "workflow_id": "auth-refactor",
  "priority": "HIGH",
  "created_at": "2024-01-01T12:00:00",
  "status": "queued",
  "execution_time_seconds": 0.0
}
```

## Integration with EVENextus

### Enhanced Execution
```python
from nexus import EVENextus
from core.workflow import WorkflowOrchestrator
from core.task_queue import TaskQueue

nexus = EVENextus()
workflows = WorkflowOrchestrator()
queues = TaskQueue()

# User submits a workflow
workflow = workflows.create_workflow("user-request-1", "Complex task chain")
# ... add tasks ...

# Enqueue workflow for user
task = queues.enqueue_task(
    user_id="alice",
    voice_command="Execute the authentication refactor workflow",
    workflow_id="user-request-1",
    priority=QueuePriority.HIGH
)

# Nexus processes next task
next_task = queues.dequeue_task("alice")
if next_task and next_task.workflow_id:
    # Get next ready task in workflow
    workflow = workflows.get_workflow(next_task.workflow_id)
    ready_tasks = workflow.get_ready_tasks()
    
    # Execute ready tasks in parallel
    for ready_task in ready_tasks:
        queues.start_task(task.task_id)
        result = nexus.process_voice_command(ready_task.command)
        queues.complete_task(task.task_id, result)
```

## CLI Examples

### Create a Multi-Step Feature Dev Workflow

```bash
# Create workflow
python -m core.workflow_cli create-workflow feature-users \
  --name "User Authentication Feature" \
  --description "Build complete user auth system"

# Add design phase
python -m core.workflow_cli add-task feature-users design \
  --command "Architecture, design user auth system" \
  --department engineering

# Add implementation phase (depends on design)
python -m core.workflow_cli add-task feature-users backend \
  --command "Engineering, implement auth backend" \
  --department engineering \
  --depends-on design

python -m core.workflow_cli add-task feature-users frontend \
  --command "Engineering, implement auth UI" \
  --department engineering \
  --depends-on design

# Add QA phase (depends on both impl)
python -m core.workflow_cli add-task feature-users qa \
  --command "QA, test user authentication" \
  --department qa \
  --depends-on backend,frontend

# Validate
python -m core.workflow_cli validate feature-users

# Show execution plan
python -m core.workflow_cli show-workflow feature-users
# Shows:
#   Layer 1: design
#   Layer 2: backend, frontend
#   Layer 3: qa
```

### Queue Tasks for Multiple Users

```bash
# Alice queues her feature work
python -m core.workflow_cli enqueue alice \
  --command "Execute the user auth feature workflow" \
  --workflow feature-users \
  --priority high

# Bob queues a bug fix (urgent)
python -m core.workflow_cli enqueue bob \
  --command "Engineering, fix critical bug" \
  --priority urgent

# Charlie queues a support task
python -m core.workflow_cli enqueue charlie \
  --command "Sales, create proposal for XYZ corp" \
  --priority normal

# Check everyone's status
python -m core.workflow_cli queue-stats

# Check alice's history
python -m core.workflow_cli history alice
```

## Architecture

```
EVENextus
├── WorkflowOrchestrator
│   ├── Workflow (dependency graph)
│   │   ├── WorkflowTask (design-schema)
│   │   ├── WorkflowTask (implement-backend) → depends on design-schema
│   │   ├── WorkflowTask (update-frontend) → depends on implement-backend
│   │   └── get_execution_order() → [[design-schema], [implement-backend], [...]]
│   └── Persistence (workflows/{id}.json)
│
└── TaskQueue
    ├── Per-user queues (alice, bob, charlie)
    │   ├── [task1] [task2] [task3] (sorted by priority)
    │   └── dequeue_task() → next task to execute
    ├── Task history (for analytics)
    └── Persistence (task_queue/{id}.json + index.json)
```

## Next Steps (Phase 5+)

1. **Integrate Workflows with Nexus** — Execute workflows through main orchestrator
2. **Analytics Dashboard** — Real-time metrics on task execution and queue depth
3. **Smart Scheduling** — Balance queues across users, estimate completion time
4. **Error Recovery** — Auto-retry failed tasks, escalate after max retries
5. **Resource Limits** — Prevent one user from consuming all resources
6. **Cost Tracking** — Per-workflow, per-user cost analysis
7. **Notifications** — Alert users when their tasks complete
8. **Web Dashboard** — Real-time view of workflows and queues

---

## System Capabilities (Phase 5)

✅ **Workflow Definition** — YAML/JSON task chains with dependencies
✅ **Dependency Resolution** — Circular dependency detection, execution planning
✅ **Parallel Execution** — Layers execute in parallel within safe bounds
✅ **Multi-User Queuing** — Per-user queues with priority levels
✅ **Task History** — Full execution history with timing and results
✅ **Persistence** — All workflows and queues saved to disk
✅ **CLI Management** — Full CLI for workflows and queues
✅ **Statistics** — Per-user and system-wide metrics

---

**Ready for Phase 5 Production: Advanced Workflows & Multi-User Execution**

From complex task chains to multi-user coordination, EVE Nexus now supports enterprise-grade workflow management.
