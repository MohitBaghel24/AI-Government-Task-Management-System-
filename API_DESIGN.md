# GovTask AI — API Design & Documentation

**Version:** 1.0 | **Base URL:** `https://api.govtask.gov.in` (Production) or `http://localhost:8000` (Dev)

---

## 📋 API Overview

### Principles
- **RESTful** architecture with semantic HTTP methods
- **Async/Await** for all I/O operations
- **Standardized error responses** with proper HTTP status codes
- **Pagination** for list endpoints (default 20 items/page)
- **Rate limiting** per role (DFO: 1000 req/hr, Field Staff: 500 req/hr)
- **JWT Bearer Token** authentication
- **Gzip compression** for responses > 1KB

### Response Format

All responses follow this wrapper:

```json
{
  "success": true,
  "status_code": 200,
  "data": { ... },
  "message": "Operation successful",
  "timestamp": "2026-05-27T10:30:45.123Z"
}
```

Error Response:

```json
{
  "success": false,
  "status_code": 400,
  "error": {
    "code": "INVALID_INPUT",
    "message": "Validation failed",
    "details": {
      "deadline": "Must be a future date"
    }
  },
  "timestamp": "2026-05-27T10:30:45.123Z"
}
```

---

## 🔐 Authentication Endpoints

### 1. Register (Phone OTP)

**POST** `/auth/register/phone`

**Request:**
```json
{
  "phone": "+919999900001",
  "name": "Rajesh Kumar",
  "role": "field_guard"
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "user_id": "uuid-123",
    "phone": "+919999900001",
    "otp_expires_in": 600,
    "message": "OTP sent to your phone"
  }
}
```

### 2. Verify OTP

**POST** `/auth/verify-otp`

**Request:**
```json
{
  "phone": "+919999900001",
  "otp": "123456"
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGc...",
    "refresh_token": "refresh_xyz...",
    "expires_in": 3600,
    "user": {
      "id": "uuid-123",
      "email": "rajesh@kawardha.gov.in",
      "phone": "+919999900001",
      "role": "field_guard",
      "name": "Rajesh Kumar",
      "division_code": "KWH"
    }
  }
}
```

### 3. Email/Password Login

**POST** `/auth/login`

**Request:**
```json
{
  "email": "dfo@kawardha.gov.in",
  "password": "dfo-demo!"
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGc...",
    "refresh_token": "refresh_xyz...",
    "expires_in": 3600,
    "user": { ... }
  }
}
```

### 4. Firebase Sign-In (OAuth)

**POST** `/auth/firebase-callback`

**Request:**
```json
{
  "id_token": "firebase_token_jwt",
  "provider": "google"
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "access_token": "our_jwt_token",
    "user": { ... }
  }
}
```

### 5. Refresh Token

**POST** `/auth/refresh`

**Headers:**
```
Authorization: Bearer {refresh_token}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGc...",
    "expires_in": 3600
  }
}
```

### 6. Logout

**POST** `/auth/logout`

**Headers:**
```
Authorization: Bearer {access_token}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Logged out successfully"
}
```

---

## 📋 Task Endpoints

### 1. Create Task (with AI)

**POST** `/tasks`

**Headers:**
```
Authorization: Bearer {token}
Content-Type: multipart/form-data
```

**Request (Multi-part):**
```
voice_file: <audio/wav or audio/mp3>    [Optional]
text_description: "Task description..."   [Optional]
priority: "high"                          [Required: low/medium/high/urgent]
deadline: "2026-06-15T18:00:00Z"         [Required]
assigned_to: "user-uuid"                  [Required]
location: "Zone 4, Kawardha"             [Required]
division_code: "KWH"                      [Optional]
language: "hi"                            [Optional: hi/en]
```

**Processing:**
1. If `voice_file` provided → Whisper API transcription
2. Merge with `text_description` or use transcript
3. GPT-4o extraction → structured data (title, action, etc.)
4. Generate government letter (PDF + email body)
5. Create task record
6. Queue notification dispatch

**Response (201):**
```json
{
  "success": true,
  "data": {
    "id": "task-uuid-123",
    "task_id": "FD-AI-2026-0045",
    "title": "Conduct Immediate Inspection - Zone 4",
    "description": "Inspect illegal logging activity...",
    "priority": "high",
    "deadline": "2026-06-15T18:00:00Z",
    "status": "pending",
    "assigned_to": {
      "id": "user-uuid",
      "name": "Rajesh Kumar",
      "phone": "+919999900001"
    },
    "assigned_by": {
      "id": "dfo-uuid",
      "name": "Officer Sharma"
    },
    "location": "Zone 4, Kawardha",
    "division_code": "KWH",
    "formatted_letter": "...government letter text...",
    "created_at": "2026-05-27T10:30:45Z",
    "updated_at": "2026-05-27T10:30:45Z"
  },
  "message": "Task created successfully. Notification sent."
}
```

### 2. Get All Tasks (Filtered & Paginated)

**GET** `/tasks`

**Query Parameters:**
```
status=pending,in_progress    [Optional: comma-separated]
priority=high,urgent           [Optional]
assigned_to=user-uuid          [Optional]
assigned_by=dfo-uuid           [Optional]
division_code=KWH              [Optional]
sort_by=deadline               [Optional: deadline, created_at, priority]
sort_order=asc                 [Optional: asc/desc]
page=1                         [Optional]
limit=20                       [Optional: max 100]
search=illegal                 [Optional: search title/description]
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "tasks": [
      {
        "id": "task-uuid-123",
        "task_id": "FD-AI-2026-0045",
        "title": "Conduct Immediate Inspection - Zone 4",
        "priority": "high",
        "status": "pending",
        "deadline": "2026-06-15T18:00:00Z",
        "assigned_to": { "id": "...", "name": "Rajesh Kumar" },
        "location": "Zone 4",
        "created_at": "2026-05-27T10:30:45Z",
        "proof_count": 0,
        "update_count": 1
      },
      { ... }
    ],
    "pagination": {
      "page": 1,
      "limit": 20,
      "total_count": 45,
      "total_pages": 3
    }
  }
}
```

### 3. Get Task Detail

**GET** `/tasks/{task_id}`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": "task-uuid-123",
    "task_id": "FD-AI-2026-0045",
    "title": "Conduct Immediate Inspection - Zone 4",
    "description": "...",
    "raw_voice_transcript": "...",
    "formatted_letter": "...government letter text...",
    "priority": "high",
    "status": "in_progress",
    "deadline": "2026-06-15T18:00:00Z",
    "assigned_to": {
      "id": "user-uuid",
      "name": "Rajesh Kumar",
      "phone": "+919999900001",
      "role": "field_guard"
    },
    "assigned_by": {
      "id": "dfo-uuid",
      "name": "Officer Sharma"
    },
    "location": "Zone 4, Kawardha",
    "division_code": "KWH",
    "language": "hi",
    "created_at": "2026-05-27T10:30:45Z",
    "updated_at": "2026-05-27T11:00:00Z",
    "proofs": [
      {
        "id": "proof-uuid-1",
        "file_url": "https://storage.googleapis.com/...",
        "file_type": "image",
        "caption": "Evidence of illegal logging",
        "uploaded_by": {
          "id": "user-uuid",
          "name": "Rajesh Kumar"
        },
        "uploaded_at": "2026-05-27T10:50:00Z"
      },
      { ... }
    ],
    "updates": [
      {
        "id": "update-uuid-1",
        "status_update": "in_progress",
        "message": "Investigation ongoing, visiting site today",
        "voice_note_url": "https://storage.googleapis.com/voice-note.mp3",
        "updated_by": {
          "id": "user-uuid",
          "name": "Rajesh Kumar"
        },
        "created_at": "2026-05-27T10:50:00Z"
      },
      { ... }
    ],
    "timeline": [
      { "event": "created", "timestamp": "2026-05-27T10:30:45Z", "by": "Officer Sharma" },
      { "event": "assigned", "timestamp": "2026-05-27T10:30:45Z", "to": "Rajesh Kumar" },
      { "event": "started", "timestamp": "2026-05-27T10:50:00Z", "by": "Rajesh Kumar" },
      { ... }
    ]
  }
}
```

### 4. Update Task

**PATCH** `/tasks/{task_id}`

**Request:**
```json
{
  "status": "in_progress",
  "priority": "urgent",
  "deadline": "2026-06-10T18:00:00Z",
  "assigned_to": "new-user-uuid"
}
```

**Response (200):**
```json
{
  "success": true,
  "data": { ... updated task object ... },
  "message": "Task updated successfully"
}
```

### 5. Add Task Update (Field Staff)

**POST** `/tasks/{task_id}/updates`

**Headers:**
```
Authorization: Bearer {token}
Content-Type: multipart/form-data
```

**Request:**
```
status_update: "in_progress"           [Required: pending/in_progress/completed/on_hold/escalated]
message: "Investigation started..."    [Required]
voice_note: <audio/wav>                [Optional]
```

**Response (201):**
```json
{
  "success": true,
  "data": {
    "id": "update-uuid-2",
    "task_id": "task-uuid-123",
    "status_update": "in_progress",
    "message": "Investigation started...",
    "voice_note_url": "https://storage.googleapis.com/voice-note-2.mp3",
    "updated_by": {
      "id": "user-uuid",
      "name": "Rajesh Kumar"
    },
    "created_at": "2026-05-27T11:00:00Z"
  },
  "message": "Status update recorded. DFO notified."
}
```

### 6. Upload Proof (Photo, Video, Audio)

**POST** `/tasks/{task_id}/proofs`

**Headers:**
```
Authorization: Bearer {token}
Content-Type: multipart/form-data
```

**Request:**
```
file: <image/png | image/jpeg | video/mp4 | audio/mp3>  [Required, max 100MB]
caption: "Illegal logging area - Zone 4 North"           [Required]
```

**Processing:**
- Compress media (resize images, transcode video)
- Upload to Firebase Cloud Storage
- Generate signed URL (24h expiry)
- Create TaskProof record
- Emit notification to task creator

**Response (201):**
```json
{
  "success": true,
  "data": {
    "id": "proof-uuid-3",
    "task_id": "task-uuid-123",
    "file_url": "https://storage.googleapis.com/govtask-proofs/...",
    "file_type": "image",
    "caption": "Illegal logging area - Zone 4 North",
    "uploaded_by": {
      "id": "user-uuid",
      "name": "Rajesh Kumar"
    },
    "uploaded_at": "2026-05-27T11:15:00Z"
  },
  "message": "Proof uploaded successfully"
}
```

### 7. Get Task Proofs (Paginated)

**GET** `/tasks/{task_id}/proofs`

**Query Parameters:**
```
page=1          [Optional]
limit=10        [Optional]
file_type=image [Optional: image/video/audio/pdf]
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "proofs": [ ... array of proofs with signed URLs ... ],
    "pagination": {
      "page": 1,
      "limit": 10,
      "total_count": 3,
      "total_pages": 1
    }
  }
}
```

### 8. Delete Task (DFO Only)

**DELETE** `/tasks/{task_id}`

**Response (200):**
```json
{
  "success": true,
  "message": "Task deleted successfully"
}
```

### 9. Get Task PDF Letter

**GET** `/tasks/{task_id}/letter.pdf`

**Response:** Binary PDF file (Content-Type: application/pdf)

---

## 👥 Employee Endpoints

### 1. Create Employee

**POST** `/employees`

**Request:**
```json
{
  "name": "Rajesh Kumar",
  "email": "rajesh@kawardha.gov.in",
  "phone": "+919999900001",
  "role": "field_guard",
  "division_code": "KWH",
  "designation": "Forest Guard",
  "skills": ["field_inspection", "wildlife_monitoring"]
}
```

**Response (201):**
```json
{
  "success": true,
  "data": {
    "id": "user-uuid",
    "name": "Rajesh Kumar",
    "email": "rajesh@kawardha.gov.in",
    "phone": "+919999900001",
    "role": "field_guard",
    "division_code": "KWH",
    "is_active": true,
    "created_at": "2026-05-27T10:30:45Z"
  }
}
```

### 2. Get All Employees (DFO)

**GET** `/employees`

**Query Parameters:**
```
division_code=KWH    [Optional]
role=field_guard     [Optional]
is_active=true       [Optional]
search=rajesh        [Optional]
page=1               [Optional]
limit=20             [Optional]
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "employees": [ ... ],
    "pagination": { ... }
  }
}
```

### 3. Get Employee Detail

**GET** `/employees/{user_id}`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": "user-uuid",
    "name": "Rajesh Kumar",
    "email": "rajesh@kawardha.gov.in",
    "phone": "+919999900001",
    "role": "field_guard",
    "division_code": "KWH",
    "is_active": true,
    "created_at": "2026-05-27T10:30:45Z",
    "stats": {
      "total_tasks_assigned": 12,
      "completed_tasks": 10,
      "completion_rate": 83.33,
      "average_completion_time_hours": 24.5,
      "pending_tasks": 2
    }
  }
}
```

### 4. Update Employee

**PATCH** `/employees/{user_id}`

**Request:**
```json
{
  "name": "Rajesh Kumar Singh",
  "designation": "Senior Forest Guard",
  "skills": ["field_inspection", "wildlife_monitoring", "patrol"]
}
```

**Response (200):**
```json
{
  "success": true,
  "data": { ... updated employee ... }
}
```

### 5. Deactivate Employee

**PATCH** `/employees/{user_id}/deactivate`

**Request:**
```json
{
  "reason": "Retirement"
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": "user-uuid",
    "is_active": false,
    "deactivated_at": "2026-05-27T12:00:00Z"
  }
}
```

---

## 📊 Reports & Analytics Endpoints

### 1. Get Dashboard Summary (DFO)

**GET** `/reports/dashboard`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "summary": {
      "total_tasks": 723,
      "pending_tasks": 180,
      "completed_tasks": 455,
      "delayed_tasks": 38,
      "urgent_tasks": 50,
      "completion_rate": 62.9
    },
    "recent_tasks": [ ... 5 most recent ... ],
    "top_performers": [ ... 5 employees by completion ... ],
    "by_priority": {
      "low": 150,
      "medium": 280,
      "high": 220,
      "urgent": 73
    },
    "by_division": {
      "KWH": 180,
      "CKH": 250,
      "KSL": 293
    },
    "ai_insights": {
      "high_risk_alert": "High concentration of delayed tasks in KWH division",
      "efficiency_tip": "Reallocate 20% of KWH tasks to less busy CKH division",
      "performance_trend": "Completion rate up 5% from last month"
    }
  }
}
```

### 2. Get Task Completion Report

**GET** `/reports/completion`

**Query Parameters:**
```
start_date=2026-05-01T00:00:00Z    [Required]
end_date=2026-05-31T23:59:59Z      [Required]
division_code=KWH                   [Optional]
by=priority|division|employee       [Optional: default priority]
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "period": {
      "start_date": "2026-05-01T00:00:00Z",
      "end_date": "2026-05-31T23:59:59Z"
    },
    "summary": {
      "total_tasks": 150,
      "completed": 95,
      "completion_rate": 63.3,
      "average_completion_time_hours": 24.5,
      "on_time_rate": 78.9
    },
    "breakdown": {
      "by_priority": [
        { "priority": "high", "total": 50, "completed": 42, "rate": 84 },
        { "priority": "medium", "total": 70, "completed": 40, "rate": 57 },
        { "priority": "low", "total": 30, "completed": 13, "rate": 43 }
      ],
      "by_division": [ ... ],
      "by_employee": [ ... ]
    },
    "charts": {
      "daily_completion": [ ... time series data ... ],
      "completion_donut": [ ... priority breakdown ... ]
    }
  }
}
```

### 3. Get Weekly Performance Report

**GET** `/reports/weekly`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "week_ending": "2026-05-31T23:59:59Z",
    "kpis": {
      "tasks_created": 45,
      "tasks_completed": 38,
      "completion_rate": 84.4,
      "average_completion_time": 20,
      "delayed_tasks": 3
    },
    "by_employee": [
      {
        "id": "user-uuid",
        "name": "Rajesh Kumar",
        "tasks_completed": 8,
        "average_time": 18,
        "completion_rate": 100,
        "rank": 1
      },
      { ... }
    ],
    "ai_summary": "Strong week with 84.4% completion. Delayed tasks concentrated in wildlife_monitoring. Recommend skill development for 2 team members."
  }
}
```

### 4. Export Report (PDF/Excel)

**GET** `/reports/export`

**Query Parameters:**
```
type=completion              [Required: completion/weekly/performance]
format=pdf                   [Required: pdf/xlsx]
start_date=2026-05-01        [Optional]
end_date=2026-05-31          [Optional]
```

**Response:** Binary file (PDF or Excel)

---

## 🔔 Notification Endpoints

### 1. Get User Notifications

**GET** `/notifications`

**Query Parameters:**
```
is_read=false     [Optional]
type=task_assigned,task_updated  [Optional]
limit=20          [Optional]
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "notifications": [
      {
        "id": "notif-uuid-1",
        "type": "task_assigned",
        "title": "New Task Assigned",
        "message": "Conduct Immediate Inspection - Zone 4",
        "task_id": "task-uuid-123",
        "is_read": false,
        "created_at": "2026-05-27T10:30:45Z",
        "action_url": "/tasks/task-uuid-123"
      },
      { ... }
    ],
    "unread_count": 5
  }
}
```

### 2. Mark Notification as Read

**PATCH** `/notifications/{notif_id}/read`

**Response (200):**
```json
{
  "success": true,
  "message": "Notification marked as read"
}
```

### 3. Mark All as Read

**PATCH** `/notifications/mark-all-read`

**Response (200):**
```json
{
  "success": true,
  "message": "All notifications marked as read"
}
```

---

## 👤 Profile Endpoints

### 1. Get Current User Profile

**GET** `/profile`

**Headers:**
```
Authorization: Bearer {token}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": "user-uuid",
    "email": "rajesh@kawardha.gov.in",
    "phone": "+919999900001",
    "name": "Rajesh Kumar",
    "role": "field_guard",
    "division_code": "KWH",
    "designation": "Forest Guard",
    "avatar_url": "https://...",
    "language_preference": "hi",
    "notifications_enabled": true,
    "created_at": "2026-01-15T08:00:00Z"
  }
}
```

### 2. Update Profile

**PATCH** `/profile`

**Request:**
```json
{
  "name": "Rajesh Kumar Singh",
  "avatar_url": "https://...",
  "language_preference": "en",
  "notifications_enabled": false
}
```

**Response (200):**
```json
{
  "success": true,
  "data": { ... updated profile ... }
}
```

### 3. Change Password

**POST** `/profile/change-password`

**Request:**
```json
{
  "current_password": "old-password",
  "new_password": "new-password",
  "confirm_password": "new-password"
}
```

**Response (200):**
```json
{
  "success": true,
  "message": "Password changed successfully"
}
```

---

## 📤 File Upload Endpoints

### 1. Get Signed Upload URL

**POST** `/uploads/get-signed-url`

**Request:**
```json
{
  "file_name": "proof_123.jpg",
  "file_type": "image/jpeg",
  "file_size": 2048576
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "upload_url": "https://storage.googleapis.com/...?signature=...",
    "file_url": "https://storage.googleapis.com/govtask-proofs/proof_123.jpg",
    "expires_in": 600
  }
}
```

### 2. Get File (Signed URL)

**GET** `/files/{file_id}`

**Response:** Redirects to signed URL with 24h expiry

---

## ⚠️ Error Codes & Messages

| Code | HTTP | Message | Cause |
|------|------|---------|-------|
| `INVALID_INPUT` | 400 | Validation failed | Missing/invalid fields |
| `UNAUTHORIZED` | 401 | Invalid or expired token | No/invalid JWT |
| `FORBIDDEN` | 403 | Insufficient permissions | Wrong role for action |
| `NOT_FOUND` | 404 | Resource not found | Task/user doesn't exist |
| `CONFLICT` | 409 | Resource already exists | Duplicate email/phone |
| `RATE_LIMITED` | 429 | Too many requests | Exceeded rate limit |
| `INTERNAL_ERROR` | 500 | Server error occurred | Bug/infrastructure issue |
| `SERVICE_UNAVAILABLE` | 503 | Service temporarily down | Maintenance/outage |

---

## 🔄 Pagination

All list endpoints support pagination:

**Request Parameters:**
```
page=1       [1-indexed page number]
limit=20     [Items per page, max 100]
sort_by=deadline
sort_order=asc
```

**Response Metadata:**
```json
{
  "pagination": {
    "page": 1,
    "limit": 20,
    "total_count": 150,
    "total_pages": 8,
    "has_next": true,
    "has_previous": false
  }
}
```

---

## 📊 Bulk Operations

### Bulk Update Tasks

**PATCH** `/tasks/bulk`

**Request:**
```json
{
  "task_ids": ["id-1", "id-2", "id-3"],
  "updates": {
    "priority": "high",
    "status": "in_progress"
  }
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "updated_count": 3,
    "failed_count": 0,
    "results": [
      { "id": "id-1", "success": true },
      { "id": "id-2", "success": true },
      { "id": "id-3", "success": true }
    ]
  }
}
```

---

## 🔄 Async Operations & Webhooks

For long-running operations (report generation, bulk exports), the API returns a job ID:

**POST** `/reports/generate-excel`

**Response (202 Accepted):**
```json
{
  "success": true,
  "data": {
    "job_id": "job-uuid-456",
    "status": "processing",
    "estimated_time_seconds": 30,
    "check_status_url": "/jobs/job-uuid-456"
  }
}
```

**Check Status:**
**GET** `/jobs/job-uuid-456`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "job_id": "job-uuid-456",
    "status": "completed",
    "download_url": "https://storage.googleapis.com/exports/report-xyz.xlsx",
    "expires_in": 3600
  }
}
```

---

## 📚 Postman Collection

Import into Postman:
```
https://api.govtask.gov.in/openapi.json
```

Or access Swagger UI at:
```
http://localhost:8000/docs
```

---

## 🛡️ Rate Limiting

### By Role

| Role | Requests/Hour | Burst |
|------|---|---|
| **DFO/Admin** | 1000 | 50 |
| **Range Officer** | 500 | 25 |
| **Field Staff** | 300 | 15 |
| **Anonymous** | 50 | 5 |

### Limits Per Endpoint

```
POST /tasks              → 10 req/min (create limit)
POST /files/upload       → 5 req/min (prevent spam)
GET /reports/*           → 20 req/hour (prevent abuse)
POST /auth/verify-otp    → 5 attempts/5min (brute force)
```

---

## 📝 API Versioning

Current version: **v1** (implicit in base URL)

Future versions will use:
```
/api/v2/tasks
/api/v3/tasks
```

Backward compatibility maintained for 6 months after new major version release.
