# GovTask Backend (FastAPI)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m app.db.bootstrap          # creates schema + seed data
uvicorn app.main:app --reload
```

## Demo accounts (seeded)

| Role     | Login                              | Password / OTP |
| -------- | ---------------------------------- | -------------- |
| DFO      | `dfo@kawardha.gov.in`              | `dfo-demo!`    |
| Employee | phone `+919999900001` (Forest Guard) | OTP `123456` (stub) |
| Employee | phone `+919999900002` (Beat Officer) | OTP `123456` (stub) |

The OTP stub accepts `123456` for any registered phone in dev.
Replace `Auth_Service` adapters with real Firebase config to switch to
live auth.

## Tests

```bash
pytest
```
