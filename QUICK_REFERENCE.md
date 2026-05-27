# GovTask AI — Quick Reference & Implementation Guide

**Version:** 1.0 | **Status:** Design Complete | **Ready for Development**

---

## 🚀 Quick Start Guide

### 1. **Architecture at a Glance**

```
User (Web/Mobile)
    ↓
React 18 + Vite Frontend (Port 5173)
    ↓ REST API (JSON)
FastAPI Backend (Port 8000)
    ↓ SQL Queries
PostgreSQL Database + External Services
    ↓
Firebase Auth | Firebase Storage | OpenAI API | Twilio | Email Service
```

### 2. **Key Stats**

| Metric | Value |
|--------|-------|
| **Frontend** | React 18, Tailwind CSS, Zustand |
| **Backend** | FastAPI (Python), SQLAlchemy, PostgreSQL |
| **Users** | 500-2,000 per district |
| **Tasks/Year** | ~36,000 |
| **Proofs/Year** | ~100,000+ |
| **Deployment** | Cloud (AWS/GCP/Azure) |
| **Uptime SLA** | 99.9% |

---

## 📋 Implementation Checklist

### Frontend Development
- [ ] Set up React 18 + Vite project structure
- [ ] Configure Zustand stores (auth, tasks, notifications)
- [ ] Create reusable components (Badge, Button, Card, Modal)
- [ ] Build page layouts (Dashboard, CreateTask, TaskDetail, etc.)
- [ ] Integrate Axios client with JWT interceptors
- [ ] Implement i18n (Hindi/English)
- [ ] Add voice recorder component (Whisper transcription)
- [ ] Setup proof upload & gallery
- [ ] Configure Recharts for analytics
- [ ] Add offline support (Service Worker)
- [ ] Write unit tests (Vitest + RTL)
- [ ] Setup Tailwind CSS utility styles
- [ ] Build responsive mobile layouts

### Backend Development
- [ ] Setup FastAPI with async routes
- [ ] Configure SQLAlchemy ORM with PostgreSQL
- [ ] Create database models (User, Task, TaskUpdate, TaskProof, etc.)
- [ ] Build authentication (Firebase + JWT)
- [ ] Implement rate limiting (SlowAPI)
- [ ] Create task CRUD endpoints
- [ ] Integrate OpenAI for task extraction
- [ ] Setup Whisper for voice transcription
- [ ] Implement file upload to Firebase Storage
- [ ] Setup Twilio for SMS/WhatsApp
- [ ] Configure email notifications (SMTP)
- [ ] Build reporting endpoints
- [ ] Setup APScheduler for daily summaries
- [ ] Add comprehensive error handling
- [ ] Write integration tests (pytest)
- [ ] Setup API documentation (Swagger/OpenAPI)

### Database Setup
- [ ] Create PostgreSQL database
- [ ] Define all tables with proper schemas
- [ ] Create indexes for performance
- [ ] Setup foreign key constraints
- [ ] Configure soft deletes
- [ ] Setup audit logging
- [ ] Test query performance
- [ ] Create backup strategy
- [ ] Setup replication (if needed)

### DevOps & Deployment
- [ ] Containerize backend (Docker)
- [ ] Setup CI/CD pipeline (GitHub Actions/GitLab CI)
- [ ] Configure environment files (.env)
- [ ] Setup cloud infrastructure (VPC, RDS, CloudRun)
- [ ] Configure load balancer & HTTPS
- [ ] Setup monitoring (CloudWatch/Datadog)
- [ ] Configure logging (structured logs)
- [ ] Setup automated backups
- [ ] Test disaster recovery
- [ ] Configure auto-scaling

### Security & Compliance
- [ ] Enable HTTPS/TLS
- [ ] Configure CORS properly
- [ ] Setup rate limiting per role
- [ ] Implement RBAC middleware
- [ ] Enable CSRF protection
- [ ] Setup secure password hashing
- [ ] Configure secure cookies
- [ ] Enable field encryption (sensitive data)
- [ ] Audit authentication flow
- [ ] Test security vulnerabilities
- [ ] Document data retention policies

### Testing & QA
- [ ] Unit tests (backend & frontend)
- [ ] Integration tests (API endpoints)
- [ ] E2E tests (Cypress/Playwright)
- [ ] Performance testing (load testing)
- [ ] Security testing (OWASP)
- [ ] Accessibility testing (WCAG 2.1 AA)
- [ ] Mobile responsiveness testing
- [ ] Browser compatibility testing

---

## 🔑 Key Implementation Details

### Authentication Flow

```javascript
// Frontend
POST /auth/login → { access_token, refresh_token }
// Store token in localStorage/cookie
// Add to headers: Authorization: Bearer {token}

// Backend
Validate JWT → Extract user info → Return protected resource
// On 401 → Try refresh → If fails, redirect to login
```

### Task Creation with AI

```
1. User speaks into microphone
2. Frontend sends audio → Backend
3. Backend calls Whisper API → Get transcript
4. Backend calls GPT-4o with prompt → Extract structured data
   (title, priority, deadline, location, action)
5. Return to frontend with preview
6. User confirms → Task created in DB
7. Generate PDF letter
8. Send notifications
```

### File Upload Flow

```
1. User selects file (photo, video, pdf)
2. Frontend requests signed URL from backend
3. Backend returns Firebase Cloud Storage signed URL
4. Frontend uploads directly to Cloud Storage
5. Frontend creates TaskProof record via API
6. Notifications sent to task creator
```

### Real-time Notifications

```
1. Database event occurs (task assigned, proof uploaded)
2. Notification Service creates notification record
3. Async job queued for dispatch
4. Send via: In-App + Email + SMS/WhatsApp
5. Update user's unread count
```

---

## 🗂️ File Structure Quick Reference

```
Frontend
├── api/client.js                    ← API configuration + interceptors
├── store/                           ← Zustand stores
│   ├── auth.js                      ← User authentication state
│   ├── tasks.js                     ← Task CRUD state
│   └── notifications.js             ← Notification state
├── hooks/                           ← Custom hooks
│   ├── useAuth.js                   ← Authentication hook
│   ├── useTasks.js                  ← Task fetching
│   └── useAsync.js                  ← Generic async hook
├── components/                      ← Reusable components
│   ├── PriorityBadge.jsx
│   ├── StatusBadge.jsx
│   ├── VoiceRecorder.jsx
│   └── ...
├── pages/                           ← Page components
│   ├── Login.jsx
│   ├── Dashboard.jsx
│   ├── CreateTask.jsx
│   ├── TaskDetail.jsx
│   ├── TaskList.jsx
│   └── ...
├── i18n/                            ← Internationalization
│   ├── en.json
│   └── hi.json
└── utils/                           ← Helper functions
    ├── api.js                       ← API wrapper functions
    ├── formatters.js                ← Date/text formatters
    └── validation.js                ← Form validation

Backend
├── app/
│   ├── main.py                      ← FastAPI app entry
│   ├── config.py                    ← Configuration
│   ├── models/                      ← SQLAlchemy models
│   │   ├── user.py
│   │   ├── task.py
│   │   ├── task_update.py
│   │   └── task_proof.py
│   ├── routers/                     ← API route handlers
│   │   ├── auth.py
│   │   ├── tasks.py
│   │   ├── employees.py
│   │   └── reports.py
│   ├── services/                    ← Business logic
│   │   ├── auth.py
│   │   ├── tasks.py
│   │   ├── ai_extract.py
│   │   └── notifications.py
│   ├── integrations/                ← External services
│   │   ├── firebase_auth.py
│   │   ├── openai_client.py
│   │   ├── twilio_client.py
│   │   └── storage.py
│   ├── security/                    ← Auth & security
│   │   ├── jwt_util.py
│   │   ├── passwords.py
│   │   └── rate_limit.py
│   ├── db/                          ← Database setup
│   │   ├── session.py
│   │   └── bootstrap.py
│   └── scheduler.py                 ← APScheduler jobs
└── tests/                           ← Test files
    ├── test_jwt.py
    ├── test_language.py
    └── test_task_transitions.py
```

---

## 🔌 API Endpoints Summary

### Most Critical Endpoints

**Task Management:**
```
POST   /tasks                        Create task (with voice/text)
GET    /tasks                        List tasks (filtered)
GET    /tasks/{id}                   Get task detail
PATCH  /tasks/{id}                   Update task
POST   /tasks/{id}/updates           Add status update
POST   /tasks/{id}/proofs            Upload proof
```

**Authentication:**
```
POST   /auth/login                   Login (email/password)
POST   /auth/verify-otp              Verify phone OTP
POST   /auth/refresh                 Refresh access token
```

**Reports:**
```
GET    /reports/dashboard            Get dashboard summary
GET    /reports/completion           Get completion report
GET    /reports/export               Export (PDF/Excel)
```

---

## 💾 Database Tables (Quick Reference)

| Table | Columns | Indexes | Purpose |
|-------|---------|---------|---------|
| **users** | id, email, phone, role, division_code, is_active | email (UNIQUE), phone (UNIQUE), role, division_code | User accounts |
| **tasks** | id, task_id, title, priority, status, deadline, assigned_to, assigned_by | task_id (UNIQUE), assigned_to, status, deadline, division_code | Task records |
| **task_updates** | id, task_id, status_update, message, voice_note_url | task_id, created_at | Status history |
| **task_proofs** | id, task_id, file_url, file_type, caption, uploaded_by | task_id, file_type, uploaded_at | Evidence files |
| **notifications** | id, user_id, type, message, is_read, created_at | user_id, is_read, created_at | Event log |
| **daily_summary** | id, date, kpis, recommendations, summary_text | date (UNIQUE) | Daily aggregates |

---

## 🎨 UI Component Checklist

**Status Badges:**
- [ ] Pending (gray)
- [ ] In Progress (blue)
- [ ] Completed (green)
- [ ] Delayed (orange)
- [ ] Escalated (red)

**Priority Badges:**
- [ ] Low (green)
- [ ] Medium (yellow)
- [ ] High (orange)
- [ ] Urgent (red)

**Core Components:**
- [ ] Button (primary, secondary, danger, loading)
- [ ] Input field (text, email, password, date)
- [ ] Select dropdown
- [ ] Modal/Dialog
- [ ] Toast/Notification
- [ ] Badge (status, priority)
- [ ] Avatar with initials
- [ ] Card
- [ ] Loading skeleton
- [ ] Timeline
- [ ] Gallery/Carousel
- [ ] Command palette
- [ ] Sidebar navigation
- [ ] Header with user menu
- [ ] Data table with pagination

---

## 🔐 Security Checklist

- [ ] All routes require JWT authentication (except /login)
- [ ] Rate limiting: DFO (1000/hr), Field Staff (500/hr)
- [ ] CORS configured for frontend domain only
- [ ] CSRF tokens on state-changing requests
- [ ] Password hashing with bcrypt (12 rounds)
- [ ] JWT tokens expire in 1 hour (refresh: 30 days)
- [ ] Sensitive fields encrypted at rest
- [ ] Signed URLs for file access (24hr expiry)
- [ ] Input validation on all endpoints
- [ ] SQL injection prevented (SQLAlchemy parameterized queries)
- [ ] XSS prevention (React auto-escaping + DOMPurify)
- [ ] HTTPS/TLS enforced in production
- [ ] Audit logging for sensitive operations
- [ ] Field error messages don't reveal system details

---

## ⚡ Performance Optimization Checklist

**Frontend:**
- [ ] Code splitting (lazy load routes)
- [ ] Component memoization (React.memo)
- [ ] Debounce/throttle event handlers
- [ ] Lazy load images
- [ ] Minify bundle
- [ ] Cache API responses
- [ ] Use service worker for offline

**Backend:**
- [ ] Database indexes on foreign keys + frequently queried fields
- [ ] Query optimization (avoid N+1)
- [ ] Caching (task counts, reports)
- [ ] Compression (gzip responses)
- [ ] Connection pooling
- [ ] Pagination (default 20 items)
- [ ] Batch operations

**Database:**
- [ ] Composite indexes for common filters
- [ ] Materialized views for reporting
- [ ] Partitioning for large tables (optional)
- [ ] Regular VACUUM & ANALYZE

---

## 🧪 Testing Strategy

### Frontend Tests
```javascript
// Unit tests for components
describe('PriorityBadge', () => {
  test('renders correct color for high priority', () => { ... });
  test('handles all priority levels', () => { ... });
});

// Integration tests for pages
test('Create task flow works end-to-end', () => { ... });

// E2E tests
test('User can create task, upload proof, and see in list', () => { ... });
```

### Backend Tests
```python
# Unit tests for services
def test_task_creation_extracts_ai_data(mock_gpt):
    # Test GPT-4o integration
    pass

# Integration tests for endpoints
def test_create_task_endpoint_returns_201():
    pass

# Database tests
def test_task_lifecycle_status_transitions():
    pass
```

---

## 📊 Monitoring & Alerts

### Key Metrics to Monitor

**Application:**
- Request rate (req/sec)
- Error rate (% of requests)
- Response latency (p50, p95, p99)
- Active concurrent users

**Business:**
- Tasks created per day
- Task completion rate
- Average completion time
- User engagement (DAU, MAU)

**Infrastructure:**
- CPU utilization
- Memory usage
- Database connections
- Storage usage
- Backup success rate

### Alert Thresholds

```
CRITICAL (Page on-call):
- API response time > 5 seconds
- Error rate > 10%
- Database unreachable
- Disk space < 5%

HIGH (Email/Slack):
- Memory usage > 80%
- Response time > 1 second
- Task creation latency > 2s
- Failed login attempts > 10/5min

INFO (Dashboard):
- Daily summary job completed
- Backup completed
- Scheduled maintenance
```

---

## 🚀 Deployment Steps

### Local Development
```bash
# Backend
cd govtask-backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m app.db.bootstrap
uvicorn app.main:app --reload

# Frontend (in another terminal)
cd govtask-frontend
npm install
cp .env.example .env
npm run dev
```

### Production Deployment
```bash
# Build frontend
npm run build  # Creates dist/

# Build backend Docker image
docker build -t govtask-backend .

# Push to container registry
docker tag govtask-backend gcr.io/project-id/govtask-backend
docker push gcr.io/project-id/govtask-backend

# Deploy to cloud platform
# (Use Terraform/CloudFormation for infrastructure)
# gcloud run deploy govtask-backend --image gcr.io/project-id/govtask-backend

# Deploy frontend to CDN
gsutil -m cp -r dist/* gs://govtask-frontend/
```

---

## 📞 Common Development Questions

### Q: How do I run the app locally?
**A:** See "Local Development" section above. Backend on 8000, frontend on 5173.

### Q: How do I add a new API endpoint?
**A:** Create router file in `/routers`, add endpoint, register in main.py. Reference API_DESIGN.md for specs.

### Q: How do I add a new database table?
**A:** Create SQLAlchemy model in `/models`, create migration with Alembic, reference DATABASE_SCHEMA.md.

### Q: How do I add a new page?
**A:** Create React component in `/pages`, add route in App.jsx, create Zustand store if needed. Reference FRONTEND_ARCHITECTURE.md.

### Q: How do I integrate a new external service?
**A:** Create adapter in `/integrations`, inject into services, implement for both real and stub. Test with stubs first.

### Q: How do I add i18n for a new language?
**A:** Add language JSON file in `/i18n`, import in index.js, add language selector in UI.

---

## 🎯 Success Criteria

### Before Launch
- [ ] All endpoints documented and tested
- [ ] Frontend screens matching design spec
- [ ] 80%+ code coverage (unit tests)
- [ ] Security audit passed (OWASP)
- [ ] Performance targets met
- [ ] Accessibility audit (WCAG 2.1 AA)
- [ ] Load tested to 1000 concurrent users
- [ ] Disaster recovery tested
- [ ] All stakeholders sign-off

### Post-Launch (First Month)
- [ ] Monitor error rates (target: < 0.5%)
- [ ] Monitor latency (p95: < 500ms)
- [ ] Gather user feedback
- [ ] Fix critical bugs within 24h
- [ ] Optimize based on usage patterns

---

## 📞 Support Resources

**Documentation:**
- System Architecture: [SYSTEM_ARCHITECTURE.md](./SYSTEM_ARCHITECTURE.md)
- API Design: [API_DESIGN.md](./API_DESIGN.md)
- Database Schema: [DATABASE_SCHEMA.md](./DATABASE_SCHEMA.md)
- UI/UX Design: [UI_UX_DESIGN.md](./UI_UX_DESIGN.md)
- Frontend Architecture: [FRONTEND_ARCHITECTURE.md](./FRONTEND_ARCHITECTURE.md)

**Getting Help:**
1. Check documentation first
2. Search codebase for similar patterns
3. Ask team leads
4. File issues with context

---

## ✅ Handoff Checklist

**Design to Development:**
- [ ] All design docs reviewed by team
- [ ] Clarifications documented
- [ ] Tool access granted (GitHub, Figma, AWS)
- [ ] Environment setup verified
- [ ] Dependencies installed
- [ ] Database created
- [ ] API keys configured
- [ ] CI/CD pipeline ready

---

**Last Updated:** May 27, 2026  
**Status:** ✅ Design Complete | Ready for Development  
**Next Step:** 🚀 Begin Sprint 1 Backend Development
