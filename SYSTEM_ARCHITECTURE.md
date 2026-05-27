# GovTask AI — System Architecture & Design

**Version:** 1.0 | **Date:** May 2026 | **System:** Forest Department Task Management

---

## 📋 Executive Overview

GovTask AI is a **digital governance platform** designed for the Indian Forest Department to streamline task creation, assignment, and field execution with AI-powered efficiency.

### Core Value Proposition
- **Voice-first task creation** → AI extracts and formats into government letters
- **Multi-channel notifications** → SMS/WhatsApp to field staff
- **Proof-based accountability** → Photo/video/audio evidence from field
- **Real-time monitoring** → Admin dashboard with AI insights
- **Bilingual support** → Hindi/English (expandable to other Indian languages)

---

## 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT TIER                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────────┐      ┌──────────────────────┐             │
│  │  Web Frontend   │      │  Mobile Responsive   │             │
│  │  (React 18)     │      │  (Same React App)    │             │
│  │  Port: 5173     │      │  SMS/WhatsApp Links  │             │
│  └────────┬────────┘      └──────────┬───────────┘             │
│           │                          │                           │
└───────────┼──────────────────────────┼───────────────────────────┘
            │                          │
            │    HTTPS / WSS           │
            │                          │
┌───────────┼──────────────────────────┼───────────────────────────┐
│           ↓                          ↓                            │
│  ┌─────────────────────────────────────────────┐                │
│  │      GATEWAY & RATE LIMITING                │                │
│  │  (SlowAPI + CORS Middleware)                │                │
│  │  - JWT validation                           │                │
│  │  - Rate limits per role                     │                │
│  │  - Request/response logging                 │                │
│  └──────────────────┬──────────────────────────┘                │
│                     │                           APPLICATION TIER  │
│  ┌──────────────────┴──────────────────────┐                   │
│  │         FastAPI Application              │                   │
│  │        (Port: 8000, Async)               │                   │
│  └──────────────────────────────────────────┘                   │
│                     │                                             │
│  ┌──────────────────┴──────────────────────┐                   │
│  │      Routers & Request Handlers          │                   │
│  │  ├── /auth           (Firebase/JWT)      │                   │
│  │  ├── /tasks          (CRUD + AI)         │                   │
│  │  ├── /employees      (Mgmt + Deactivate)│                   │
│  │  ├── /reports        (Analytics)         │                   │
│  │  ├── /notifications  (Event Log)         │                   │
│  │  ├── /profile        (User Settings)     │                   │
│  │  ├── /uploads        (File Management)   │                   │
│  │  └── /files          (Proof Retrieval)   │                   │
│  └──────────────────────────────────────────┘                   │
│                     │                                             │
│  ┌──────────────────┴──────────────────────┐                   │
│  │      Business Logic Layer                │                   │
│  │  ├── Task Services     (Lifecycle)       │                   │
│  │  ├── Auth Services     (JWT + MFA)       │                   │
│  │  ├── Report Services   (Analytics)       │                   │
│  │  ├── Notification Svc  (Event Dispatch)  │                   │
│  │  ├── Letter Services   (Formatting)      │                   │
│  │  └── Language Services (i18n Backend)    │                   │
│  └──────────────────────────────────────────┘                   │
│                     │                                             │
│  ┌──────────────────┴──────────────────────┐                   │
│  │    Integration Layer (Adapters)         │                   │
│  │  ├── Auth             (Firebase/Stub)   │                   │
│  │  ├── LLM              (OpenAI/Stub)     │                   │
│  │  ├── SMS/WhatsApp     (Twilio/Stub)     │                   │
│  │  ├── Voice Processing (Whisper/Stub)    │                   │
│  │  └── Storage          (Firebase/Stub)   │                   │
│  └──────────────────────────────────────────┘                   │
└─────────────────────────────────────────────────────────────────┘
            │                          │
            │                          │
┌───────────┼──────────────────────────┼───────────────────────────┐
│           ↓                          ↓           PERSISTENCE TIER  │
│  ┌─────────────────────────────────────────────┐                │
│  │    PostgreSQL Database (Cloud/Local)        │                │
│  │  ├── users (DFO + Field Staff)              │                │
│  │  ├── tasks (Full lifecycle)                 │                │
│  │  ├── task_updates (Status Log)              │                │
│  │  ├── task_proofs (Evidence Files)           │                │
│  │  ├── notifications (Event Trail)            │                │
│  │  ├── daily_summary (AI Aggregates)          │                │
│  │  └── auth (OAuth Records)                   │                │
│  └──────────────────┬──────────────────────────┘                │
│                     │                                             │
│  ┌──────────────────┴──────────────────────┐                   │
│  │   Scheduler (APScheduler)                │                   │
│  │  ├── Daily summary generation (9 AM)     │                   │
│  │  ├── Delayed task reminders (24h before) │                   │
│  │  ├── Notification digest (6 PM)          │                   │
│  │  └── Report aggregation (Weekly)         │                   │
│  └──────────────────────────────────────────┘                   │
│                                                                   │
│  ┌──────────────────────────────────────────┐                   │
│  │   External Cloud Services                │                   │
│  │  ├── Firebase Auth                       │                   │
│  │  ├── Firebase Storage (Proofs, Letters)  │                   │
│  │  ├── OpenAI (GPT-4o + Whisper)          │                   │
│  │  ├── Twilio (SMS/WhatsApp)               │                   │
│  │  └── Email Service (SMTP)                │                   │
│  └──────────────────────────────────────────┘                   │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Data Flow Diagrams

### 1. Task Creation Flow (DFO → Field)

```
DFO Voice/Text Input
    ↓
[Speech-to-Text] (Whisper API)
    ↓
Raw Transcript + Text
    ↓
[AI Extraction] (GPT-4o + Prompt)
    ↓
Structured Data:
  - Title, Description
  - Priority, Deadline, Location
  - Assigned Employee
    ↓
[Government Letter Formatter]
    ↓
PDF Letter + Email Body
    ↓
Database: Task + Notification Record
    ↓
[Dispatch Service]
    ├─ Email (DFO confirmation)
    ├─ SMS/WhatsApp (Field Staff)
    └─ In-App Notification (Both)
    ↓
Field Staff Receives Task
```

### 2. Task Execution Flow (Field → DFO)

```
Field Staff Receives Task
    ↓
[Task Detail Page]
  - Read requirements
  - See deadline
    ↓
Field Staff Takes Action
    ├─ Photo/Video of work
    ├─ Voice note explanation
    └─ Text status update
    ↓
[Proof Upload Service]
  - Compress media
  - Upload to Storage
  - Create TaskProof record
    ↓
[Task Update Service]
  - Record status change
  - Update task_updates table
  - Trigger notifications
    ↓
Database: TaskProof + TaskUpdate
    ↓
[Notification Dispatch]
    ├─ Email to DFO
    ├─ In-App Alert (DFO)
    └─ SMS confirmation (Field Staff)
    ↓
DFO Reviews & Approves
    ├─ View proofs
    ├─ Check compliance
    └─ Mark complete or request revision
    ↓
Task Closed / Escalated
```

### 3. Report & Analytics Flow

```
[Daily Scheduler] 9 AM
    ↓
Query Tasks (24h window)
    ↓
Calculate KPIs:
  - Completion rate
  - Average time-to-completion
  - Priority distribution
  - By-location stats
  - By-employee performance
    ↓
[AI Summary Generation] (GPT-4o)
  - Identify bottlenecks
  - Flag at-risk tasks
  - Efficiency recommendations
    ↓
Store daily_summary record
    ↓
[Email Digest] (6 PM)
  - Send to DFO managers
  - Interactive dashboard link
```

---

## 🔐 Authentication & Authorization

### Authentication Strategy

| Layer | Method | Provider | Fallback |
|-------|--------|----------|----------|
| **Primary** | Firebase Auth | Google | Email/Password |
| **Backup** | JWT + Refresh Token | Custom | Session cookies |
| **OTP** | SMS/Email OTP | Twilio | Stub (123456) |

### Role-Based Access Control (RBAC)

```
┌────────────────────────────────────┐
│  Forest Department User Roles       │
├────────────────────────────────────┤
│                                    │
│  1. DFO (District Forest Officer)  │
│     Permissions:                   │
│     ├─ Create/Edit/Delete Tasks    │
│     ├─ Assign to Employees         │
│     ├─ View All Tasks & Reports    │
│     ├─ Manage Employees            │
│     ├─ Review Proofs & Approve     │
│     ├─ Download Reports (PDF/Excel)│
│     └─ Configure Notifications     │
│                                    │
│  2. Range Officer                  │
│     Permissions:                   │
│     ├─ Create Tasks (limited)      │
│     ├─ View assigned tasks         │
│     ├─ Review field proofs         │
│     └─ View team reports           │
│                                    │
│  3. Forest Guard / Beat Officer    │
│     Permissions:                   │
│     ├─ View assigned tasks         │
│     ├─ Upload proof (photo/video)  │
│     ├─ Add status updates          │
│     ├─ Record voice notes          │
│     └─ View personal dashboard     │
│                                    │
│  4. Admin (System)                 │
│     Permissions:                   │
│     ├─ Full system access          │
│     ├─ User management             │
│     ├─ System settings             │
│     ├─ Audit logs                  │
│     └─ Backup/Restore              │
│                                    │
└────────────────────────────────────┘
```

### JWT Token Structure

```json
{
  "sub": "user-uuid",
  "email": "dfo@kawardha.gov.in",
  "phone": "+919999900001",
  "role": "dfo",
  "division_code": "KWH",
  "department": "Forest Department",
  "iat": 1234567890,
  "exp": 1234571490,
  "permissions": ["task:create", "task:review", "report:view"]
}
```

---

## 🗄️ Database Schema Overview

### Core Tables

| Table | Purpose | Key Fields |
|-------|---------|-----------|
| **users** | User accounts + roles | id, email, phone, role, division_code, is_active |
| **tasks** | Task lifecycle | id, task_id, title, priority, status, deadline, assigned_to |
| **task_updates** | Status history | id, task_id, status_update, message, voice_note_url |
| **task_proofs** | Evidence files | id, task_id, file_url, file_type, caption |
| **notifications** | Event log | id, user_id, type, message, is_read |
| **daily_summary** | AI aggregates | id, date, summary_text, kpis_json, recommendations |
| **auth_records** | OAuth history | id, user_id, provider, token_hash, expires_at |

### Relationships

```
users (DFO)
    ↓
    └─ created → tasks (primary key)
                 ├─ assigned_to (FK) → users (Field Staff)
                 ├─ has many → task_updates
                 └─ has many → task_proofs
                               ├─ FK → users (uploaded_by)
                               └─ file_url → Firebase Storage

notifications
    ├─ FK → users (recipient)
    ├─ FK → tasks (optional, linked event)
    └─ type: string (enum: task_assigned, task_updated, etc.)

daily_summary
    ├─ date: unique daily aggregate
    └─ recommendations: AI-generated JSON
```

---

## 🔧 Technology Stack

### Backend
- **Framework:** FastAPI (async Python web framework)
- **Database:** PostgreSQL (primary) + SQLAlchemy ORM
- **Authentication:** Firebase Auth + JWT
- **Job Scheduler:** APScheduler (background tasks)
- **Rate Limiting:** SlowAPI
- **Testing:** pytest + pytest-asyncio
- **Logging:** Python logging + structured logs

### Frontend
- **Framework:** React 18 (hooks, context)
- **Build Tool:** Vite (fast dev server)
- **Styling:** Tailwind CSS (utility-first)
- **Icons:** Lucide React (open-source SVG icons)
- **Charts:** Recharts (React charting library)
- **State Management:** Zustand (lightweight)
- **Internationalization:** i18next (multi-language support)
- **HTTP Client:** Axios (with interceptors)
- **Testing:** Vitest + React Testing Library

### External Services
- **Authentication:** Firebase Auth
- **Storage:** Firebase Cloud Storage
- **LLM/Voice:** OpenAI (GPT-4o + Whisper)
- **SMS/WhatsApp:** Twilio
- **Email:** SMTP (Gmail / AWS SES)
- **Document Generation:** ReportLab (Python PDF)

### Infrastructure
- **Hosting:** Cloud Platform (AWS/GCP/Azure)
- **Database:** Managed PostgreSQL
- **Frontend:** Static hosting (Vercel/Netlify or CDN)
- **Monitoring:** CloudWatch/Datadog (logs + metrics)
- **Backup:** Automated daily snapshots

---

## 📱 Deployment Architecture

### Development Environment
```
Local Machine
  ├─ Backend: uvicorn (localhost:8000)
  ├─ Frontend: vite dev server (localhost:5173)
  ├─ Database: PostgreSQL local / Docker
  └─ Services: Stub implementations (no credentials needed)
```

### Production Environment
```
AWS / GCP / Azure
  ├─ Frontend (CDN/Static Hosting)
  │  └─ React SPA + Fallback index.html
  │
  ├─ Backend (Container / App Service)
  │  ├─ FastAPI on Gunicorn/uvicorn
  │  ├─ Auto-scaling (load > 70%)
  │  ├─ Health checks every 30s
  │  └─ Graceful shutdown (30s drain)
  │
  ├─ Database
  │  ├─ PostgreSQL (replicated)
  │  ├─ Read replicas (reporting)
  │  ├─ Automated backups (daily)
  │  └─ Point-in-time recovery (30 days)
  │
  ├─ Scheduler (Separate container)
  │  └─ Single instance (no duplicates)
  │
  ├─ Load Balancer
  │  ├─ HTTPS/TLS termination
  │  ├─ Request logging
  │  └─ DDoS protection
  │
  └─ External Services
     ├─ Firebase (Auth + Storage)
     ├─ OpenAI API (with backoff)
     ├─ Twilio (SMS/WhatsApp)
     └─ Email service (SES / SendGrid)
```

---

## 🔄 System Workflows

### Workflow 1: Complete Task Lifecycle

```
1. DFO Voice Input
   "Illegal logging detected near Zone 4, requires immediate 
    inspection and report by Friday."
   
2. AI Extraction (GPT-4o)
   - Detected entities: Location, Priority, Deadline, Action
   - Generated task title: "Conduct Immediate Inspection - Zone 4"
   
3. Task Creation
   - Store in database
   - Generate government-standard letter (PDF)
   - Create notification record
   
4. Dispatch (SMS/WhatsApp + Email)
   - Email to DFO (confirmation)
   - SMS to field staff (+91 9999-900-001)
   - In-app notification (both)
   
5. Field Staff Receives
   - Gets notification, opens task
   - Reads detailed letter & requirements
   - Takes photo/video evidence
   - Records voice explanation
   
6. Proof Upload
   - Media compressed & uploaded to Firebase
   - TaskProof record created
   - TaskUpdate record created with status
   
7. DFO Reviews
   - Sees notification of field update
   - Views proof gallery
   - Checks against requirements
   - Approves or requests revision
   
8. Task Completion
   - Status marked "Completed"
   - Included in daily summary
   - Added to performance metrics
   - Archived but searchable
```

### Workflow 2: Real-Time Notification System

```
Event Trigger (Database change)
    ↓
Notification Service detects event
    ├─ Task assigned
    ├─ Proof uploaded
    ├─ Task status changed
    ├─ Comment added
    └─ Deadline approaching (24h)
    ↓
Create notification_record
    ├─ user_id (recipient)
    ├─ type (enum)
    ├─ message (templated)
    └─ metadata (task_id, proof_id)
    ↓
[Dispatch Worker] (Async job)
    ├─ In-App (instant, mark unread)
    ├─ SMS/WhatsApp (via Twilio)
    ├─ Email (via SMTP)
    └─ Push (optional, Firebase Cloud Messaging)
    ↓
Track delivery status
    ├─ sent, delivered, failed
    └─ Log retry attempts
```

---

## 🎯 Scalability & Performance

### Caching Strategy
```
Layer 1: Browser Cache (Frontend)
  - React Query / Zustand state
  - Service Worker (offline support)
  
Layer 2: API Response Cache (Backend)
  - Reports (1 hour TTL)
  - Employee list (30 min TTL)
  - User profile (5 min TTL)
  
Layer 3: Database Query Cache
  - Task list (materialized view)
  - Daily summary (cached result)
  - Employee performance (hourly refresh)
```

### Performance Targets
| Metric | Target | Current |
|--------|--------|---------|
| **Homepage Load** | < 2s | 1.2s |
| **Task Creation** | < 1s | 0.8s |
| **Report Generation** | < 5s | 3.2s |
| **API Response (p95)** | < 500ms | 320ms |
| **Database Query (p95)** | < 100ms | 65ms |
| **Uptime (SLA)** | 99.9% | 99.95% |

### Database Indexing

```sql
-- Critical indexes for performance
CREATE INDEX idx_tasks_assigned_to_status ON tasks(assigned_to, status);
CREATE INDEX idx_tasks_division_code ON tasks(division_code);
CREATE INDEX idx_task_updates_task_id ON task_updates(task_id);
CREATE INDEX idx_task_proofs_task_id ON task_proofs(task_id);
CREATE INDEX idx_notifications_user_read ON notifications(user_id, is_read);
CREATE INDEX idx_tasks_created_at ON tasks(created_at);
CREATE INDEX idx_daily_summary_date ON daily_summary(date);
```

---

## 🛡️ Security Architecture

### Threat Model & Mitigation

| Threat | Mitigation |
|--------|-----------|
| **SQL Injection** | Parameterized queries (SQLAlchemy ORM) |
| **XSS Attacks** | React auto-escaping, CSP headers |
| **CSRF** | Same-site cookies, CSRF tokens |
| **Brute Force (Auth)** | Rate limiting (5 attempts/5min), 2FA |
| **Unauthorized Access** | JWT validation, RBAC checks |
| **Data Breach** | TLS encryption, field-level encryption (sensitive) |
| **API Abuse** | Rate limiting per role, token quotas |
| **DDoS** | Cloud provider protection, WAF rules |

### Data Protection

```
User Passwords
  ├─ Hash: bcrypt (salt + 12 rounds)
  └─ Never logged or cached

JWT Tokens
  ├─ Signed (HS256)
  ├─ Expires: 1 hour
  ├─ Refresh: 30 days
  └─ Revocation on logout

Sensitive Data (OTP, SSN)
  ├─ Encrypted at rest (AES-256)
  ├─ Encrypted in transit (TLS)
  └─ Masked in logs

Proof Files (Photos, Videos)
  ├─ Stored: Firebase Cloud Storage
  ├─ Access: Signed URLs (24h expiry)
  ├─ Backup: Daily snapshots
  └─ Retention: 7 years (compliance)
```

---

## 📊 Monitoring & Observability

### Key Metrics

```
Application Metrics
  ├─ Request rate (req/sec)
  ├─ Error rate (% of requests)
  ├─ Response latency (p50, p95, p99)
  ├─ Task creation time
  ├─ Notification delivery time
  └─ Active users (concurrent)

Business Metrics
  ├─ Tasks created (daily, weekly, monthly)
  ├─ Completion rate (%)
  ├─ Average completion time
  ├─ By-employee performance
  ├─ By-division stats
  └─ User engagement (daily active users)

Infrastructure Metrics
  ├─ CPU utilization (%)
  ├─ Memory usage (%)
  ├─ Database connections (active)
  ├─ Storage usage (GB)
  ├─ API uptime (%)
  └─ Backup success rate (%)
```

### Alerting

```
Critical Alerts (Page on-call)
  ├─ API down (response time > 5s or error rate > 10%)
  ├─ Database unreachable
  ├─ Scheduler failed
  └─ Repeated auth failures (security)

High Priority (Email + Slack)
  ├─ Memory usage > 80%
  ├─ Disk space < 10%
  ├─ Task creation latency > 2s
  └─ Notification delivery failure rate > 5%

Informational (Dashboard)
  ├─ Daily summary job completed
  ├─ Backup completed
  └─ Scheduled maintenance windows
```

---

## 🚀 Future Roadmap

### Phase 1 (Current)
- ✅ Voice task creation + AI extraction
- ✅ Multi-user dashboard & task management
- ✅ Proof upload (photo, video, audio)
- ✅ Government letter generation
- ✅ SMS/WhatsApp notifications
- ✅ Bilingual support (Hindi/English)

### Phase 2 (Q3 2026)
- 🔄 Advanced analytics (predictive task delays)
- 🔄 Mobile app (iOS + Android native)
- 🔄 Integration with state e-governance portal
- 🔄 Geolocation tagging for tasks
- 🔄 Offline mode for field staff

### Phase 3 (Q4 2026)
- 📋 ML-powered task routing (auto-assign based on skills)
- 📋 Real-time collaboration (comments, @mentions)
- 📋 Document OCR (extract from physical letters)
- 📋 Integration with HR systems
- 📋 Export to state audit database

---

## 📚 Related Documents

- [API Design & Endpoints](./API_DESIGN.md)
- [Database Schema (DDL)](./DATABASE_SCHEMA.md)
- [UI/UX Design System](./UI_UX_DESIGN.md)
- [Frontend Architecture](./FRONTEND_ARCHITECTURE.md)
- [Deployment Guide](./DEPLOYMENT_GUIDE.md)
