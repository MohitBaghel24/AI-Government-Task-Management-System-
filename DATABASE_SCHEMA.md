# GovTask AI — Database Schema Design

**Version:** 1.0 | **Database:** PostgreSQL 13+ | **ORM:** SQLAlchemy 2.0

---

## 📋 Database Overview

### Design Principles
- **Normalized schema** (3NF) for data integrity
- **Soft deletes** where applicable (is_deleted flag)
- **Audit trail** via timestamps and update tracking
- **Jsonb fields** for flexible metadata
- **Optimized indexing** for common queries
- **Foreign key constraints** for referential integrity

---

## 📊 Entity-Relationship Diagram

```
┌──────────────────────┐
│      users           │
├──────────────────────┤
│ id (PK, UUID)        │
│ email (UNIQUE)       │
│ phone (UNIQUE)       │
│ name                 │
│ password_hash        │
│ role                 │◄─────┐
│ division_code        │      │
│ is_active            │      │
│ avatar_url           │      │
│ language_preference  │      │
│ created_at           │      │
│ updated_at           │      │
└──────────────────────┘      │
        ▲                      │
        │                      │
        │          (assigned_by)
        │                      │
        └──────────────────────┤
               (assigned_to)   │
                               │
┌──────────────────────┐       │
│      tasks           │       │
├──────────────────────┤       │
│ id (PK, UUID)        │       │
│ task_id (UNIQUE)  ◄──┼───────┘
│ title                │
│ description          │
│ raw_voice_transcript │
│ formatted_letter     │
│ priority             │───┐
│ deadline             │   │
│ status               │   │
│ assigned_by (FK)  ◄──┘   │
│ assigned_to (FK)  ◄──────┐
│ department           │    │
│ location             │    │
│ division_code        │    │
│ language             │    │
│ created_at           │    │
│ updated_at           │    │
└──────────────────────┘    │
        │                   │
        ├───────────────┬───┴─────────┐
        │               │             │
        │ (1:N)         │ (1:N)       │
        │               │             │
┌───────┴────────┐  ┌───┴────────────┴────┐
│  task_updates  │  │   task_proofs       │
├────────────────┤  ├─────────────────────┤
│ id (PK, UUID)  │  │ id (PK, UUID)       │
│ task_id (FK) ◄─┤  │ task_id (FK) ◄──────┤
│ updated_by (FK)│  │ uploaded_by (FK)    │
│ status_update  │  │ file_url            │
│ message        │  │ file_type           │
│ voice_note_url │  │ caption             │
│ created_at     │  │ file_size_bytes     │
│                │  │ duration_seconds    │
│                │  │ uploaded_at         │
└────────────────┘  └─────────────────────┘

        ▲                       ▲
        │                       │
        │ (FK: updated_by)      │ (FK: uploaded_by)
        │                       │
        └───────────┬───────────┘
                    │
            ┌───────┴────────┐
            │                │
        (users table)
```

---

## 🗄️ Table Definitions

### 1. `users` Table

**Purpose:** User accounts, roles, authentication metadata

```sql
CREATE TABLE users (
    id VARCHAR(36) PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255),
    role VARCHAR(20) NOT NULL,  -- dfo, range_officer, field_guard, beat_officer, admin
    division_code VARCHAR(10) NOT NULL,  -- KWH, CKH, KSL, etc.
    designation VARCHAR(100),
    is_active BOOLEAN DEFAULT true,
    avatar_url VARCHAR(500),
    language_preference VARCHAR(5) DEFAULT 'en',  -- en, hi, mr, etc.
    notifications_enabled BOOLEAN DEFAULT true,
    phone_verified BOOLEAN DEFAULT false,
    email_verified BOOLEAN DEFAULT false,
    last_login_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    deleted_at TIMESTAMP WITH TIME ZONE  -- soft delete
);

CREATE UNIQUE INDEX idx_users_email_active ON users(email) WHERE deleted_at IS NULL;
CREATE UNIQUE INDEX idx_users_phone_active ON users(phone) WHERE deleted_at IS NULL;
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_division_code ON users(division_code);
CREATE INDEX idx_users_is_active ON users(is_active);
```

**Roles Enum:**
```
dfo             → District Forest Officer (full access)
range_officer   → Manages sub-division
field_guard     → Ground level enforcement
beat_officer    → Senior field supervisor
admin           → System administrator
```

---

### 2. `tasks` Table

**Purpose:** Core task records with lifecycle tracking

```sql
CREATE TABLE tasks (
    id VARCHAR(36) PRIMARY KEY,
    task_id VARCHAR(40) UNIQUE NOT NULL,  -- FD-AI-2026-0045, AO-3890, etc.
    
    -- Content
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    raw_voice_transcript TEXT DEFAULT '',
    formatted_letter TEXT DEFAULT '',
    
    -- Classification
    priority VARCHAR(10) NOT NULL CHECK (priority IN ('low', 'medium', 'high', 'urgent')),
    status VARCHAR(20) NOT NULL DEFAULT 'pending' 
        CHECK (status IN ('pending', 'in_progress', 'completed', 'on_hold', 'escalated', 'rejected')),
    
    -- Assignment
    assigned_by VARCHAR(36) NOT NULL REFERENCES users(id),
    assigned_to VARCHAR(36) NOT NULL REFERENCES users(id),
    
    -- Context
    department VARCHAR(100) DEFAULT 'Forest Department',
    location VARCHAR(200) NOT NULL,
    division_code VARCHAR(10) NOT NULL,
    language VARCHAR(5) DEFAULT 'hi',
    
    -- Temporal
    deadline TIMESTAMP WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- Indexes for common queries
CREATE UNIQUE INDEX idx_tasks_task_id ON tasks(task_id);
CREATE INDEX idx_tasks_assigned_to ON tasks(assigned_to);
CREATE INDEX idx_tasks_assigned_by ON tasks(assigned_by);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_priority ON tasks(priority);
CREATE INDEX idx_tasks_division_code ON tasks(division_code);
CREATE INDEX idx_tasks_deadline ON tasks(deadline);
CREATE INDEX idx_tasks_created_at ON tasks(created_at DESC);
-- Composite indexes for common filters
CREATE INDEX idx_tasks_assigned_to_status ON tasks(assigned_to, status);
CREATE INDEX idx_tasks_division_status ON tasks(division_code, status);
CREATE INDEX idx_tasks_deadline_status ON tasks(deadline, status);
```

**Status Lifecycle:**

```
                    ┌────────────────┐
                    │    PENDING     │
                    │ (Just created) │
                    └────────┬───────┘
                             │
                             ▼
                    ┌────────────────┐
                    │  IN_PROGRESS   │◄─────┐
                    │ (Field started)│      │
                    └────────┬───────┘      │
                             │              │
                        ┌────┴────┐         │
                        │          │        │
                        ▼          ▼        │
                ┌────────────┐ ┌─────────┐ │
                │ ON_HOLD    │ │ESCALATED│ │
                │(Paused)    │ │(To DFO) │ │
                └────┬───────┘ └────┬────┘ │
                     │             │       │
                     └─────┬───────┘       │
                           │               │
                           ▼               │
                    ┌────────────────┐    │
                    │    REJECTED    │◄───┘
                    │  (Revise now)  │
                    └────────────────┘
                    
                    OR
                    
                           │
                           ▼
                    ┌────────────────┐
                    │   COMPLETED    │
                    │ (Field + DFO)  │
                    └────────────────┘
```

---

### 3. `task_updates` Table

**Purpose:** Status change history with proof of work

```sql
CREATE TABLE task_updates (
    id VARCHAR(36) PRIMARY KEY,
    task_id VARCHAR(36) NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    updated_by VARCHAR(36) NOT NULL REFERENCES users(id),
    
    -- Status progression
    status_update VARCHAR(20) NOT NULL 
        CHECK (status_update IN ('pending', 'in_progress', 'completed', 'on_hold', 'escalated', 'rejected')),
    message TEXT NOT NULL,
    voice_note_url VARCHAR(500),
    
    -- Metadata
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_task_updates_task_id ON task_updates(task_id);
CREATE INDEX idx_task_updates_updated_by ON task_updates(updated_by);
CREATE INDEX idx_task_updates_created_at ON task_updates(created_at);
CREATE INDEX idx_task_updates_task_status ON task_updates(task_id, status_update);
```

**Example Flow:**

```
Task: "Inspect firebreak - Zone 4"
Deadline: June 15, 2026

Update #1 (May 27, 10:30 AM)
  Status: pending → in_progress
  Message: "Heading to Zone 4. Estimated arrival 2 PM"
  Voice Note: 12 seconds

Update #2 (May 27, 2:45 PM)
  Status: in_progress
  Message: "Inspection in progress. Found 3 damaged sections."
  Proofs uploaded: 5 photos + 1 video
  Voice Note: 45 seconds

Update #3 (May 27, 4:15 PM)
  Status: completed
  Message: "Inspection complete. Report attached."
  Proofs uploaded: 1 PDF report + 2 photos of repairs
```

---

### 4. `task_proofs` Table

**Purpose:** Evidence files (photos, videos, audio, documents)

```sql
CREATE TABLE task_proofs (
    id VARCHAR(36) PRIMARY KEY,
    task_id VARCHAR(36) NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    uploaded_by VARCHAR(36) NOT NULL REFERENCES users(id),
    
    -- File information
    file_url VARCHAR(500) NOT NULL,
    file_type VARCHAR(10) NOT NULL 
        CHECK (file_type IN ('image', 'video', 'audio', 'pdf', 'document')),
    file_size_bytes INTEGER,
    caption VARCHAR(500) NOT NULL,
    
    -- Metadata
    duration_seconds INTEGER,  -- for audio/video
    dimensions VARCHAR(20),     -- for images (WxH)
    uploaded_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    deleted_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_task_proofs_task_id ON task_proofs(task_id);
CREATE INDEX idx_task_proofs_uploaded_by ON task_proofs(uploaded_by);
CREATE INDEX idx_task_proofs_file_type ON task_proofs(file_type);
CREATE INDEX idx_task_proofs_uploaded_at ON task_proofs(uploaded_at);
```

**File Type Distribution:**
- **image** (JPEG, PNG) → 70% of proofs
- **video** (MP4, WebM) → 20% of proofs
- **pdf** (Reports, documents) → 8% of proofs
- **audio** (Voice notes) → 2% of proofs

---

### 5. `notifications` Table

**Purpose:** Event log for all user notifications

```sql
CREATE TABLE notifications (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Notification content
    type VARCHAR(50) NOT NULL 
        CHECK (type IN (
            'task_assigned', 'task_updated', 'proof_uploaded',
            'task_completed', 'task_delayed', 'deadline_approaching',
            'proof_rejected', 'comment_added', 'system_alert'
        )),
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    
    -- Context
    task_id VARCHAR(36) REFERENCES tasks(id) ON DELETE SET NULL,
    related_user_id VARCHAR(36) REFERENCES users(id) ON DELETE SET NULL,
    metadata JSONB,  -- flexible data (proof_id, comment_id, etc.)
    
    -- Status
    is_read BOOLEAN DEFAULT false,
    is_archived BOOLEAN DEFAULT false,
    
    -- Temporal
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    read_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_notifications_user_id ON notifications(user_id);
CREATE INDEX idx_notifications_is_read ON notifications(user_id, is_read);
CREATE INDEX idx_notifications_type ON notifications(type);
CREATE INDEX idx_notifications_created_at ON notifications(created_at DESC);
CREATE INDEX idx_notifications_task_id ON notifications(task_id);
-- Composite for "unread notifications of user"
CREATE INDEX idx_notifications_user_unread ON notifications(user_id, is_read, created_at DESC);
```

**Notification Types:**

| Type | Triggered By | Recipient |
|------|---|---|
| `task_assigned` | DFO creates + assigns | Field staff |
| `task_updated` | Field staff updates status | DFO |
| `proof_uploaded` | Field staff uploads file | DFO |
| `task_completed` | Status → completed | DFO |
| `task_delayed` | Status → on_hold/escalated | DFO |
| `deadline_approaching` | Scheduler (24h before) | Both |
| `proof_rejected` | DFO requests revision | Field staff |
| `comment_added` | DFO comments on proof | Field staff |
| `system_alert` | System events | Admins |

---

### 6. `daily_summary` Table

**Purpose:** AI-generated daily aggregates (KPIs + insights)

```sql
CREATE TABLE daily_summary (
    id VARCHAR(36) PRIMARY KEY,
    date DATE UNIQUE NOT NULL,
    
    -- Aggregated metrics
    summary_text TEXT NOT NULL,  -- Human-readable AI summary
    summary_language VARCHAR(5) DEFAULT 'en',
    
    -- KPIs (JSON for flexibility)
    kpis JSONB NOT NULL,  -- {
                           --   "total_tasks": 45,
                           --   "completed": 38,
                           --   "completion_rate": 84.4,
                           --   "avg_time_hours": 20.5,
                           --   "by_division": { "KWH": 15, "CKH": 20, ... },
                           --   "by_priority": { "low": 5, "medium": 15, "high": 18, "urgent": 7 }
                           -- }
    
    -- AI-generated recommendations
    recommendations JSONB,  -- {
                            --   "bottlenecks": [...],
                            --   "high_performers": [...],
                            --   "at_risk_tasks": [...],
                            --   "efficiency_tips": [...]
                            // }
    
    -- Generation
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    generated_by VARCHAR(36) REFERENCES users(id)  -- typically system/scheduler
);

CREATE INDEX idx_daily_summary_date ON daily_summary(date DESC);
CREATE INDEX idx_daily_summary_generated_at ON daily_summary(generated_at DESC);
```

**Example KPI Structure:**
```json
{
  "date": "2026-05-27",
  "total_tasks": 45,
  "completed_today": 38,
  "pending": 5,
  "delayed": 2,
  "completion_rate": 84.4,
  "avg_completion_time_hours": 20.5,
  "on_time_rate": 91.6,
  "by_division": {
    "KWH": { "total": 15, "completed": 12, "rate": 80 },
    "CKH": { "total": 20, "completed": 18, "rate": 90 },
    "KSL": { "total": 10, "completed": 8, "rate": 80 }
  },
  "by_priority": {
    "low": { "total": 5, "completed": 2, "rate": 40 },
    "medium": { "total": 15, "completed": 14, "rate": 93 },
    "high": { "total": 18, "completed": 17, "rate": 94 },
    "urgent": { "total": 7, "completed": 5, "rate": 71 }
  },
  "top_performers": [
    { "user_id": "...", "name": "Rajesh Kumar", "completed": 8 },
    { "user_id": "...", "name": "Priya Patel", "completed": 7 }
  ]
}
```

---

### 7. `auth_records` Table

**Purpose:** OAuth history and authentication audit trail

```sql
CREATE TABLE auth_records (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- OAuth details
    provider VARCHAR(50) NOT NULL,  -- firebase, google, email, phone
    provider_user_id VARCHAR(255),
    token_hash VARCHAR(255),
    
    -- Temporal
    authenticated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE,
    last_used_at TIMESTAMP WITH TIME ZONE,
    
    -- Device info
    ip_address VARCHAR(45),
    user_agent VARCHAR(500),
    device_id VARCHAR(100)
);

CREATE INDEX idx_auth_records_user_id ON auth_records(user_id);
CREATE INDEX idx_auth_records_provider ON auth_records(provider);
CREATE INDEX idx_auth_records_authenticated_at ON auth_records(authenticated_at DESC);
```

---

### 8. `audit_logs` Table (Optional but Recommended)

**Purpose:** Track all sensitive operations for compliance

```sql
CREATE TABLE audit_logs (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) REFERENCES users(id),
    action VARCHAR(100) NOT NULL,  -- task_created, task_deleted, user_deactivated, etc.
    resource_type VARCHAR(50),  -- task, user, report, etc.
    resource_id VARCHAR(36),
    changes JSONB,  -- before/after values
    ip_address VARCHAR(45),
    user_agent VARCHAR(500),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_resource_type ON audit_logs(resource_type);
CREATE INDEX idx_audit_logs_action ON audit_logs(action);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at DESC);
```

---

## 🔑 Constraints & Relationships

### Foreign Key Constraints

```sql
ALTER TABLE tasks ADD CONSTRAINT fk_tasks_assigned_by 
    FOREIGN KEY (assigned_by) REFERENCES users(id);
    
ALTER TABLE tasks ADD CONSTRAINT fk_tasks_assigned_to 
    FOREIGN KEY (assigned_to) REFERENCES users(id);
    
ALTER TABLE task_updates ADD CONSTRAINT fk_task_updates_task 
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE;
    
ALTER TABLE task_updates ADD CONSTRAINT fk_task_updates_user 
    FOREIGN KEY (updated_by) REFERENCES users(id);
    
ALTER TABLE task_proofs ADD CONSTRAINT fk_task_proofs_task 
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE;
    
ALTER TABLE task_proofs ADD CONSTRAINT fk_task_proofs_user 
    FOREIGN KEY (uploaded_by) REFERENCES users(id);
```

### Check Constraints

```sql
-- Task status must follow lifecycle
ALTER TABLE tasks ADD CONSTRAINT check_task_status 
    CHECK (status IN ('pending', 'in_progress', 'completed', 'on_hold', 'escalated', 'rejected'));

-- Priority must be valid
ALTER TABLE tasks ADD CONSTRAINT check_priority 
    CHECK (priority IN ('low', 'medium', 'high', 'urgent'));

-- Deadline must be in future
ALTER TABLE tasks ADD CONSTRAINT check_deadline 
    CHECK (deadline > created_at);
```

---

## 📈 Performance Optimization

### Query Patterns & Indexes

**1. "List all pending tasks for employee"**
```sql
-- Query
SELECT * FROM tasks 
WHERE assigned_to = $1 AND status = 'pending'
ORDER BY deadline ASC;

-- Index
CREATE INDEX idx_tasks_assigned_to_status ON tasks(assigned_to, status);
```

**2. "Count completed tasks by division (daily)"**
```sql
-- Query
SELECT division_code, COUNT(*) 
FROM tasks 
WHERE created_at >= NOW() - INTERVAL '1 day' 
  AND status = 'completed'
GROUP BY division_code;

-- Index
CREATE INDEX idx_tasks_division_status_date 
    ON tasks(division_code, status, created_at DESC);
```

**3. "Find overdue tasks"**
```sql
-- Query
SELECT * FROM tasks 
WHERE deadline < NOW() 
  AND status != 'completed'
ORDER BY deadline ASC;

-- Index
CREATE INDEX idx_tasks_deadline_status 
    ON tasks(deadline, status);
```

**4. "User's unread notifications"**
```sql
-- Query
SELECT * FROM notifications 
WHERE user_id = $1 AND is_read = false
ORDER BY created_at DESC;

-- Index
CREATE INDEX idx_notifications_user_unread 
    ON notifications(user_id, is_read, created_at DESC);
```

### Query Caching Strategy

```
Cache Layer           TTL         Query Pattern
────────────────────────────────────────────────
Task counts (by div) 1 hour       Daily summary generation
Employee stats       30 min       Employee detail page
Task list (user)     5 min        Dashboard, My Tasks page
Recent tasks         5 min        Recently updated tasks
Reports              1 hour       Report generation
```

---

## 🗂️ Materialized Views (Optional)

For heavy reporting workloads:

```sql
CREATE MATERIALIZED VIEW task_performance_daily AS
SELECT 
    DATE(tasks.created_at) as task_date,
    tasks.division_code,
    COUNT(*) as total_tasks,
    SUM(CASE WHEN tasks.status = 'completed' THEN 1 ELSE 0 END) as completed,
    ROUND(100.0 * SUM(CASE WHEN tasks.status = 'completed' THEN 1 ELSE 0 END) 
        / COUNT(*), 2) as completion_rate,
    AVG(EXTRACT(EPOCH FROM (tasks.updated_at - tasks.created_at)) / 3600)::INT 
        as avg_completion_time_hours
FROM tasks
GROUP BY DATE(tasks.created_at), tasks.division_code
ORDER BY task_date DESC;

-- Refresh daily
REFRESH MATERIALIZED VIEW task_performance_daily;

-- Index on view
CREATE INDEX idx_task_perf_date_division 
    ON task_performance_daily(task_date DESC, division_code);
```

---

## 💾 Backup & Recovery

### Backup Strategy

```
Daily Full Backups
├─ 9:00 AM UTC (before peak hours)
├─ Retention: 30 days
└─ Storage: Cloud backup service (AWS RDS, GCP Cloud SQL, etc.)

Hourly Incremental Backups
├─ Every hour
├─ Retention: 7 days
└─ Point-in-time recovery: Last 7 days

Weekly Long-Term Archive
├─ Every Sunday
├─ Retention: 1 year
└─ Storage: Glacier / Cold storage
```

### Recovery Procedures

```
Scenario 1: Data Corruption (Recent)
1. Restore from latest backup (< 1 hour old)
2. Verify data integrity
3. Resume operations

Scenario 2: Major Incident (Old)
1. Restore from point-in-time (specify exact timestamp)
2. Perform integrity checks
3. Monitor for anomalies

Scenario 3: Disaster (Full Loss)
1. Restore from weekly archive
2. Re-apply transaction logs (from backup)
3. Validate all tables and relationships
```

---

## 🔒 Data Privacy & Retention

### Data Retention Policy

| Data Type | Retention | Notes |
|-----------|-----------|-------|
| **Task records** | 7 years | Government compliance |
| **Proofs (files)** | 7 years | Evidence retention |
| **Notifications** | 90 days | Auto-delete after 3 months |
| **Auth logs** | 1 year | Security audit trail |
| **User profiles** | 2 years after deactivation | GDPR right to erasure |

### Encryption at Rest

```sql
-- Sensitive fields encrypted (transparent to app)
CREATE TABLE users (
    ...
    phone VARCHAR(20) ENCRYPTED,     -- pgcrypto extension
    email VARCHAR(255) ENCRYPTED,
    ...
);

-- Enable encryption
CREATE EXTENSION pgcrypto;
```

---

## 📊 Database Statistics & Monitoring

### Estimated Growth

```
Scenario: Forest Department with 500 employees, 10 divisions

Monthly Task Creation: ~3,000 tasks
Annual Tasks: ~36,000
5-Year Horizon: ~180,000 tasks

Average Proofs per Task: 3
Estimated Proofs (5 years): ~540,000
Average File Size: 2.5 MB
Storage Needed (5 years): ~1.35 TB (just proofs)

Database Size Estimate:
├─ Tasks table: ~50 MB
├─ Proofs: ~1.35 TB (in storage service, not DB)
├─ Updates/Notifications: ~500 MB
└─ Total DB: ~3-5 GB (compressed)
```

### Monitoring Queries

```sql
-- Check table sizes
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Index usage
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_scan,
    idx_tup_read,
    idx_tup_fetch
FROM pg_stat_user_indexes
ORDER BY idx_scan DESC;

-- Slow queries
SELECT 
    query,
    calls,
    total_time,
    mean_time,
    max_time
FROM pg_stat_statements
WHERE mean_time > 100  -- > 100ms
ORDER BY total_time DESC;
```

---

## 🔄 Migration Path (Schema Versioning)

Using Alembic for Python:

```
alembic/
├── versions/
│   ├── 001_initial_schema.py
│   ├── 002_add_voice_transcript.py
│   ├── 003_add_formatted_letter.py
│   └── 004_create_daily_summary.py
└── env.py
```

```bash
# Create migration
alembic revision --autogenerate -m "Add field to users"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

---

## 📝 Related Documents

- [System Architecture](./SYSTEM_ARCHITECTURE.md)
- [API Design](./API_DESIGN.md)
- [UI/UX Design System](./UI_UX_DESIGN.md)
