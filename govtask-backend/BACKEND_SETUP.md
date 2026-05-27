# GovTask Backend Setup Guide

## ✅ Quick Start (Local Development)

### 1. **Environment Setup**
```bash
cd govtask-backend

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. **Initialize Database**
```bash
# Create schema and seed demo data
python -m app.db.bootstrap

# Expected output:
# Bootstrap complete.
```

### 3. **Start Backend Server**
```bash
# Run with auto-reload for development
uvicorn app.main:app --reload

# Should see:
# INFO:     Uvicorn running on http://127.0.0.1:8000
# INFO:     Started reloader process
# INFO:     Scheduler started
# INFO:     Application startup complete.
```

### 4. **Verify Setup**
```bash
# Test health check
curl http://localhost:8000/healthz
# Response: {"status":"ok"}

# Check setup status
curl http://localhost:8000/setup
# Shows: Database ✓, Environment vars, Settings

# Access API documentation
# Swagger UI: http://localhost:8000/docs
# ReDoc:      http://localhost:8000/redoc
```

---

## 📊 Demo Accounts (After Bootstrap)

### DFO (Divisional Forest Officer)
- **Email:** `dfo@kawardha.gov.in`
- **Password:** `dfo-demo!`
- **Role:** dfo
- **Division:** Kawardha (KWD)

### Field Staff (Employee)
- **Phone:** `+919999900001`
- **OTP:** `123456` (development mode)
- **Role:** employee
- **Name:** Ramesh Kumar (Forest Guard)

### Additional Employees (Phone Login)
- **Beat Officer:** `+919999900002` (Suresh Yadav)
- **Range Officer:** `+919999900003` (Pooja Verma)

---

## 🔧 Configuration Files

### `.env` (Development)
```env
# Create in govtask-backend/ root if needed

# Database (default: SQLite for dev)
DATABASE_URL=sqlite:///./dev.db
# Production: postgresql://user:pass@host:5432/dbname

# JWT Configuration
JWT_SIGNING_KEY=dev-only-change-me-change-me-change-me
# Production: use a strong random key (min 32 chars)

# CORS (frontend URL)
CORS_ALLOWED_ORIGINS=http://localhost:5173

# External Services (all optional for development)
FIREBASE_CREDENTIALS=        # Firebase service account JSON
FIREBASE_STORAGE_BUCKET=     # gs://bucket-name
OPENAI_API_KEY=              # For voice transcription & summaries
TWILIO_ACCOUNT_SID=          # For SMS/WhatsApp
TWILIO_AUTH_TOKEN=
TWILIO_FROM_SMS=             # +1-xxx-xxx-xxxx
TWILIO_FROM_WHATSAPP=        # +1-xxx-xxx-xxxx

# Local Storage (for file uploads in dev)
LOCAL_STORAGE_ROOT=./storage
LOCAL_STORAGE_PUBLIC_BASE=http://localhost:8000/files

# Scheduler (IST timezone)
DAILY_SUMMARY_HOUR_IST=18    # 6 PM IST
DAILY_SUMMARY_MINUTE_IST=0
```

---

## 📚 API Endpoints

### Authentication
- `POST /auth/phone/start` — Request OTP for phone login
- `POST /auth/phone/verify` — Verify OTP and get tokens
- `POST /auth/email/login` — Email/password login
- `POST /auth/refresh` — Refresh access token
- `GET /auth/me` — Get current user profile

### Tasks
- `GET /tasks` — List all tasks
- `POST /tasks` — Create new task
- `GET /tasks/{id}` — Get task details
- `PATCH /tasks/{id}` — Update task status
- `POST /tasks/{id}/updates` — Add task update
- `POST /tasks/{id}/proofs` — Upload proof (image/video/audio/pdf)

### Employees
- `GET /employees` — List employees
- `POST /employees` — Create new employee
- `GET /employees/{id}` — Get employee details
- `PATCH /employees/{id}` — Update employee
- `PATCH /employees/{id}/deactivate` — Deactivate employee

### Reports
- `GET /reports/dashboard` — KPI dashboard
- `GET /reports/completion` — Task completion analytics
- `GET /reports/weekly` — Weekly summary

### Notifications
- `GET /notifications` — List user notifications
- `PATCH /notifications/{id}` — Mark as read

### Uploads
- `POST /uploads/voice` — Upload voice recording
- `POST /uploads/init` — Initiate file upload

### Files
- `GET /files/{key}` — Download file

---

## 🧪 Testing the Backend

### Test with curl
```bash
# Get root
curl http://localhost:8000/

# Get setup status
curl http://localhost:8000/setup

# Email login
curl -X POST http://localhost:8000/auth/email/login \
  -H "Content-Type: application/json" \
  -d '{"email":"dfo@kawardha.gov.in","password":"dfo-demo!"}'

# This returns:
# {
#   "access_token": "eyJ0...",
#   "refresh_token": "eyJ0...",
#   "expires_in": 28800
# }

# Use token to get user info
curl http://localhost:8000/auth/me \
  -H "Authorization: Bearer eyJ0..."
```

### Test with Python
```python
import requests

BASE = "http://localhost:8000"

# Login
resp = requests.post(f"{BASE}/auth/email/login", json={
    "email": "dfo@kawardha.gov.in",
    "password": "dfo-demo!"
})
token = resp.json()["access_token"]

# Get user
resp = requests.get(f"{BASE}/auth/me", headers={
    "Authorization": f"Bearer {token}"
})
print(resp.json())

# List tasks
resp = requests.get(f"{BASE}/tasks", headers={
    "Authorization": f"Bearer {token}"
})
print(resp.json())
```

---

## 🗄️ Database Schema

**8 Core Tables:**
1. **users** — DFO, field staff, super admins
2. **tasks** — Forest management tasks assigned
3. **task_updates** — Status updates on tasks
4. **task_proofs** — Photos/videos/audio proof of completion
5. **notifications** — User notifications (task assigned, updated, etc)
6. **daily_summary** — Daily KPI summaries (generated 6 PM IST)
7. **auth_records** — OAuth/authentication session logs
8. **audit_logs** — Compliance audit trail (7-year retention)

---

## 🔒 Security Features

✅ **JWT Authentication**
- Access tokens (8 hours)
- Refresh tokens (7 days)
- Token expiration & refresh endpoint

✅ **Rate Limiting**
- DFO: 1000 req/hour
- Field Staff: 500 req/hour
- Global: 100 req/minute per IP

✅ **CORS**
- Frontend CORS enabled for localhost:5173
- Production: Configure CORS_ALLOWED_ORIGINS

✅ **Password Security**
- bcrypt hashing with salts
- Validation rules (min 8 chars, etc)

✅ **Input Validation**
- Pydantic schemas for all requests
- SQL injection protection via ORM

---

## 📊 Scheduler Jobs

Runs automatically on startup:

1. **Daily Summary** (6 PM IST)
   - Generates completion stats
   - Uses GPT-4o or stub for summaries
   - Stored in daily_summary table

2. **Task Reminders** (Every 1 hour)
   - Finds tasks due in next 24 hours
   - Sends notifications
   - Respects user language preference

3. **Notification Retry** (Every 5 minutes)
   - Retries failed notifications
   - Exponential backoff

---

## 🐛 Troubleshooting

### Port 8000 already in use
```bash
# Find process using port 8000
lsof -i :8000

# Kill it
kill -9 <PID>

# Or use different port
uvicorn app.main:app --port 8001
```

### Database locked (SQLite)
```bash
# Remove old database and reinitialize
rm dev.db dev.db-shm dev.db-wal
python -m app.db.bootstrap
```

### Virtual environment issues
```bash
# Deactivate and delete
deactivate
rm -rf .venv

# Recreate
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### CORS errors in frontend
```bash
# Check CORS_ALLOWED_ORIGINS in config.py or .env
# Should include your frontend URL (http://localhost:5173)
curl -i -X OPTIONS http://localhost:8000/tasks \
  -H "Origin: http://localhost:5173" \
  -H "Access-Control-Request-Method: GET"
```

---

## 🚀 Production Deployment

### 1. **Environment Variables**
```bash
# Use PostgreSQL instead of SQLite
DATABASE_URL=postgresql://user:pass@host:5432/govtask

# Generate strong JWT keys
JWT_SIGNING_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")

# Configure Firebase
FIREBASE_CREDENTIALS=<service-account-json>
FIREBASE_STORAGE_BUCKET=gs://govtask-prod

# Configure OpenAI
OPENAI_API_KEY=sk-...

# Configure Twilio
TWILIO_ACCOUNT_SID=ACxxx
TWILIO_AUTH_TOKEN=xxx
```

### 2. **Database Migration**
```bash
# Ensure PostgreSQL is running
# Data will be created automatically by SQLAlchemy on startup

# For large datasets, consider:
# - Running bootstrap on staging first
# - Using database backups
# - Testing recovery procedures
```

### 3. **Run with Gunicorn** (WSGI server)
```bash
pip install gunicorn

gunicorn -w 4 -k uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile - \
  app.main:app
```

### 4. **Docker Deployment**
```bash
# Build image
docker build -t govtask-backend .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://... \
  -e OPENAI_API_KEY=sk-... \
  govtask-backend
```

---

## 📞 Support

- **API Docs:** http://localhost:8000/docs (Swagger)
- **Setup Status:** http://localhost:8000/setup
- **Health Check:** http://localhost:8000/healthz
- **Logs:** Check terminal output or application logs

---

**Status:** ✅ Ready for Development & Testing
