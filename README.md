# GovTask AI — Forest Division Edition 🌿

Digital governance platform for the Forest Department: a DFO creates and assigns
tasks (by voice or text), the system formats them into government-standard
letters, notifies field staff via SMS / WhatsApp, and collects proof-based
updates from the field.

> _Jungle se jaankari tak — digital governance for forest officers._

## Features

- **AI-powered task creation** — voice (Whisper) or text input, GPT-4o extracts
  fields and produces a Hindi/English government letter.
- **Role-based access** — Super Admin, DFO, and field employees, with division
  scoping enforced server-side.
- **Authentication** — Phone OTP for field staff, email/password for DFO,
  optional Google OAuth, JWT (8h) + refresh tokens (7d).
- **Status workflow** — pending → in_progress → completed / delayed /
  cancelled, with transition validation.
- **Proof uploads** — image / video / audio / PDF, 50 MB limit, MIME validation,
  atomic rollback on failure.
- **Notifications** — Twilio SMS + WhatsApp with retry/backoff and audit log,
  24h ±5 min deadline reminders.
- **Government-format letters** — Hindi (`वन विभाग, छत्तीसगढ़ शासन`) and English,
  rendered to PDF via ReportLab with Devanagari font support.
- **Reports** — daily AI summary, weekly performance chart, completion donut,
  per-employee performance, PDF export.
- **Hindi-first UI** — i18n with auto language detection and per-user override.
- **Premium dashboard** — dark forest top bar, icon stat cards, AI Insights
  side panel, command palette (⌘K), proof gallery with lightbox, full task
  timeline.

## Tech stack

| Layer | Stack |
| --- | --- |
| Frontend | React 18, Vite, TailwindCSS, Zustand, react-i18next, Recharts, lucide-react |
| Backend | FastAPI (Python 3.11+), SQLAlchemy 2, Pydantic, slowapi, APScheduler |
| Database | PostgreSQL (SQLite for dev/tests) |
| Auth | Firebase Authentication + internal JWT |
| AI / NLP | OpenAI GPT-4o + Whisper, langdetect |
| Notifications | Twilio (SMS + WhatsApp) |
| Storage | Firebase Storage (local FS in dev) |
| PDF | ReportLab |
| Deployment | Railway (backend) + Vercel (frontend) |

## Repo layout

```
.
├── govtask-backend/    FastAPI service
├── govtask-frontend/   React + Vite UI
├── .kiro/              Spec (requirements / design / tasks)
└── .github/workflows/  CI pipeline
```

## Quick start

### Backend

```bash
cd govtask-backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env             # adjust DB URL, secrets, etc.
python -m app.db.bootstrap       # seed schema + demo users + tasks
uvicorn app.main:app --reload
```

The API will be on http://localhost:8000 and OpenAPI docs at
http://localhost:8000/docs.

### Frontend

```bash
cd govtask-frontend
npm install
cp .env.example .env             # set VITE_API_BASE_URL
npm run dev
```

Frontend runs on http://localhost:5173.

## Demo accounts (seeded by bootstrap)

| Role | Login | Credential |
| --- | --- | --- |
| DFO | `dfo@kawardha.gov.in` | password `dfo-demo!` |
| Forest Guard | `+919999900001` | OTP `123456` (stub) |
| Beat Officer | `+919999900002` | OTP `123456` (stub) |
| Range Officer | `+919999900003` | OTP `123456` (stub) |

Replace the stubs by setting real `FIREBASE_CREDENTIALS`, `OPENAI_API_KEY`,
`TWILIO_*` values in `govtask-backend/.env`.

## Tests

```bash
# Backend
cd govtask-backend && pytest

# Frontend
cd govtask-frontend && npm test
```

CI runs both on every push (see `.github/workflows/ci.yml`).

## Spec

See [`.kiro/specs/govtask-forest-division/requirements.md`](.kiro/specs/govtask-forest-division/requirements.md)
for the full functional and non-functional requirements (R1–R22) in EARS
format.

## License

MIT — see [`LICENSE`](LICENSE).
