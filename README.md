# ORBIT — Personal AI Life Management System

**Current application version: 1.2.0**

ORBIT is a multi-user web application designed to act as a personal chief of staff. It keeps a user-controlled record of tasks, goals, events, people, memories and uploaded reference documents, then uses that context to produce daily briefings and personalised guidance.

This repository contains the complete self-contained ORBIT release currently implemented. It is deployable as one FastAPI application with PostgreSQL. External account integrations are deliberately not simulated: Gmail and Google Calendar OAuth, voice calling and push notifications are not connected in this release.

## What works in this release

### Accounts and privacy
- Public self-registration and sign-in.
- Argon2id password hashing and signed, expiring JWT access tokens.
- Data isolation by authenticated account on every user-owned endpoint.
- Optional owner-only Admin Console with server-enforced administrator authorization, account suspension/reactivation and administrative audit history.
- Profile and IANA timezone settings.
- Optional cloud-AI consent toggle. It is off by default.
- JSON data export and account deletion.
- Basic security response headers.

### Personal context
- Long-term memories with categories, importance and pinning.
- People and relationship context entered by the user, including important dates.
- Goals with progress tracking and target dates.
- Explicit life-graph relationships between memories, tasks, goals and people. ORBIT does not fabricate connections.

### Planning and daily intelligence
- Tasks with life-area tags, priority, optional due date and completion state.
- Personal calendar events with type, time, location and notes.
- A timezone-aware daily briefing showing overdue tasks, tasks due today, upcoming events, near-term tasks, active goals and important dates.
- Workload and goal progress insights based only on data the user chose to track.

### Knowledge Hub
- Upload TXT, Markdown, CSV, JSON, PDF and DOCX files (8 MB maximum per file).
- Text extraction and storage in PostgreSQL, not on the app's ephemeral filesystem.
- Keyword search with relevant excerpts.
- Relevant excerpts can be retrieved into cloud-AI context when cloud AI is enabled.
- OCR for scanned/image-only PDFs is not included.

### ORBIT assistant and Action Centre
- Persistent, resumable conversations.
- A calm, professional chief-of-staff persona.
- Context from saved memories, open tasks, goals, people, events and relevant document excerpts.
- OpenAI-compatible chat-completions endpoint support (provider, model and base URL are configurable).
- AI tool calling can prepare in-app task, goal, memory or event proposals.
- Users must approve a proposal before the corresponding in-app record is created.
- Without a configured cloud model, deterministic local guidance and explicit task/memory proposal commands remain available.

## Important boundaries — do not overclaim these

- Gmail and Google Calendar are not connected. The ORBIT calendar stores events users add directly.
- Action approvals execute supported changes inside ORBIT. They do not send emails, book appointments or modify third-party accounts.
- Voice interaction, background push notifications and browser/device control are not included.
- Knowledge search is lexical/keyword-based, not vector/embedding semantic search.
- This release does not provide email verification, self-service password reset, subscription billing or a support-ticket service. Add these before operating a large public SaaS.
- The app is a personal organisation aid, not a medical, legal, financial or emergency service.

## Technology

- Python 3.12
- FastAPI + Uvicorn
- SQLAlchemy 2 + PostgreSQL (SQLite supported for local development)
- Argon2id password hashing + JWT authentication
- Vanilla HTML/CSS/JavaScript frontend served by FastAPI
- OpenAI-compatible LLM API with function/tool calling
- pypdf and python-docx for document text extraction
- Docker and Render Blueprint
- Pytest API and isolation tests

## Run locally on Windows PowerShell

On Windows, the easiest start is to run `start_orbit.ps1` (or use the commands below). On macOS/Linux, run `chmod +x start_orbit.sh && ./start_orbit.sh`. The script creates a virtual environment, installs dependencies, generates a local signing secret, loads `.env` and starts the server.

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\start_orbit.ps1
```

Manual setup:

```powershell
cd path\to\orbit-personal-ai
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env`. Generate a signing secret in PowerShell:

```powershell
[Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(32))
```

Paste that value as `SECRET_KEY`. Then start the app:

```powershell
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000. API documentation is at http://127.0.0.1:8000/docs.

The default local database is `orbit.db` (SQLite). The application loads `.env` automatically. For cloud AI, configure `LLM_API_KEY`, `LLM_BASE_URL` and `LLM_MODEL` in `.env`, restart the app, sign in and explicitly enable cloud AI in Settings. Relevant saved context is sent to the configured provider only after the user enables that option.

## Run with Docker Compose

```powershell
Copy-Item .env.example .env
# Set a unique SECRET_KEY in .env first.
docker compose up --build
```

Open http://localhost:8000. Docker Compose runs PostgreSQL and the ORBIT web application. Stop with `Ctrl+C`, then `docker compose down`. Add `-v` only when you intentionally want to delete the local database volume.

## Deploy to Render

1. Create a new GitHub repository named `orbit-personal-ai` and push this project to its `main` branch.
2. In Render, choose **New → Blueprint** and connect that GitHub repository.
3. Render reads `render.yaml`. The Blueprint provisions one web service and one PostgreSQL database in Singapore.
4. Review the plan and expected charges before approving. The supplied Blueprint uses a small always-on web plan and a small paid Postgres plan so that the database does not expire like Render's free Postgres instances.
5. Optionally provide `LLM_API_KEY` in the Render environment. The app boots without it, but chat remains in local-intelligence mode.
6. Wait for the service to become Live, open its URL, and create an account.

The current Blueprint's smallest paid Render compute plans are listed at approximately US$7/month for the web service and US$6/month for Postgres, before taxes, bandwidth, optional AI API usage or plan changes. Verify current pricing in your Render dashboard before approving. Render documents that free Postgres databases expire after 30 days, so the Blueprint intentionally does not use a free database. See [Render compute plans](https://render.com/docs/compute-plans), [Render pricing](https://render.com/pricing), and [free-instance limitations](https://render.com/docs/free).

## Administrator console

The Admin Console is enabled only for an existing account explicitly designated by the deployment owner.

1. Create your normal ORBIT account first and sign in once.
2. In the Render service, open **Environment** and set `ORBIT_ADMIN_EMAIL` to the exact email address of that existing account.
3. Save the variable and allow Render to redeploy/restart the service.
4. Sign out and sign back in. The **Admin console** entry will appear in the sidebar.

For local development, set `ORBIT_ADMIN_EMAIL` in `.env` to an existing local account email and restart the app. The startup bootstrap promotes only an account that already exists and only when no administrator has previously been designated; public registration never grants admin privileges from an email match. The owner role is stored in PostgreSQL and persists across redeploys. Changing the environment variable later will not silently add or transfer administrator access.

The console shows aggregate service counts, database/application status, account metadata and administrative access-change history. It can suspend or reactivate ordinary accounts. It does **not** expose users' memories, tasks, goals, events, conversations, document text or uploaded private content. Administrator accounts cannot be suspended through the console, and the administrator cannot suspend or self-delete their own account. Keep the Render dashboard and its environment-variable access restricted to the deployment owner.

If `ORBIT_ADMIN_EMAIL` is unset or does not match an existing account at bootstrap time, no administrator is created and the Admin Console remains hidden. Configure the variable and restart after the owner account exists. This release intentionally supports one owner administrator; transferring ownership requires controlled database maintenance.

## Environment variables

| Variable | Purpose |
|---|---|
| `APP_NAME` | Display/API application name (default `ORBIT`) |
| `ENVIRONMENT` | `development` or `production`; production requires a strong secret |
| `SECRET_KEY` | At least 32 random characters in production |
| `DATABASE_URL` | PostgreSQL URL in production; SQLite default locally |
| `ACCESS_TOKEN_MINUTES` | JWT lifetime (default 10,080 minutes / 7 days) |
| `ORBIT_ADMIN_EMAIL` | Optional email of an already-registered account to designate as the deployment administrator |
| `LLM_API_KEY` | Optional server-side AI provider key |
| `LLM_BASE_URL` | OpenAI-compatible API base URL |
| `LLM_MODEL` | Provider model name |

Never commit `.env`, API keys, database URLs or production secrets.

## Tests

```powershell
python -m pytest -q
node --check app/static/app.js
```

The test suite covers health and UI responses, registration, account separation, CRUD workflows, action approval, knowledge upload/search, life-graph relationship ownership, briefing, insights, export, account deletion, administrator authorization and account suspension/reactivation.

## Project structure

```text
orbit-personal-ai/
├── app/
│   ├── main.py             # FastAPI API, models, auth, AI and business logic
│   └── static/
│       ├── index.html      # Single-page application shell
│       ├── styles.css      # Responsive visual system
│       └── app.js          # Frontend navigation and API interactions
├── tests/                  # API and account-isolation tests
├── start_orbit.ps1         # One-command Windows startup
├── start_orbit.sh          # One-command macOS/Linux startup
├── .github/workflows/ci.yml # Automated tests on pushes and pull requests
├── START_HERE.md           # Quick start instructions
├── USER_GUIDE.md           # End-user instructions
├── ARCHITECTURE.md         # System design and data flow
├── DEPLOYMENT_CHECKLIST.md # Production/beta deployment checks
├── PUBLISH_TO_GITHUB.md    # GitHub + Render publishing steps
├── RESUME_ENTRY.md         # Accurate portfolio/resume wording
├── Dockerfile
├── docker-compose.yml
├── render.yaml
├── requirements.txt
├── .env.example
├── PRIVACY_POLICY_TEMPLATE.md
├── TERMS_TEMPLATE.md
└── SECURITY.md
```

## Before inviting public users

The app is functionally usable for a small private beta, but a real public SaaS launch still needs owner-specific operational setup: a verified domain, reviewed privacy/terms documents, an email provider for verification and password reset, provider billing/limits, monitoring and backups, security review, abuse/rate controls, and OAuth setup for external services. Do not invite users to store highly sensitive records until those operational controls have been reviewed.

## Suggested portfolio description

**ORBIT — Personal AI Life Management System**  
Built a multi-user AI personal-management application using FastAPI, PostgreSQL and an OpenAI-compatible tool-calling interface. Implemented user-scoped persistent memory, contextual conversations, document retrieval, goals, people and calendar management, timezone-aware daily briefings, explicit life-graph relationships, and approval-gated in-app actions. Added Argon2id authentication, account data export/deletion, Docker deployment and automated API/isolation tests.

Only publish this wording after you have personally deployed and verified the features listed above.
