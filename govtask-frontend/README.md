# GovTask Frontend (React + Vite)

Premium dashboard UI: Recharts charts, lucide icons, command palette,
status timeline, proof gallery, voice notes on status updates, edit
modal, profile settings, Hindi/English i18n.

```bash
npm install
cp .env.example .env
npm run dev
```

The dev server runs on http://localhost:5173 and expects the backend on
http://localhost:8000 (configurable via `VITE_API_BASE_URL`).

## Routes

| Path | Access | Description |
| --- | --- | --- |
| `/login` | public | Phone OTP or email/password |
| `/` | any | DFO dashboard (charts + AI summary) or employee mobile dashboard |
| `/tasks` | any | Filterable task list |
| `/tasks/new` | DFO | Voice / text creation with AI draft |
| `/tasks/:id` | any | Task detail, timeline, proofs, edit, PDF |
| `/employees` | DFO | Add / search / deactivate |
| `/reports` | DFO | Weekly chart, completion donut, performance table, AI summary |
| `/notifications` | any | Per-task log (DFO) or per-user feed |
| `/settings` | any | Profile + language |

## Premium touches

- Hero login screen with brand panel.
- ⌘K command palette to jump to tasks / employees.
- Recharts bar + donut, animated stat cards, completion ring.
- Status timeline on each task with voice notes inline.
- Proof gallery (image previews, file-type icons).
- Voice notes captured via MediaRecorder for status updates.
- Hindi-first i18n with one-click language toggle.
- Tailwind v3 with custom forest palette and motion utilities.
