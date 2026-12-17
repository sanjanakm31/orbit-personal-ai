# ORBIT Architecture

## System overview

ORBIT is intentionally a single deployable web application for its first release. The code is layered by responsibility inside `app/main.py` so it can be split into packages/services later without introducing distributed-system complexity before it is needed.

```text
Browser (HTML / CSS / JavaScript)
        │ same-origin JSON API + bearer token
        ▼
FastAPI application
  ├── Authentication and account ownership
  ├── Personal context API
  │     ├── Memories
  │     ├── Tasks and goals
  │     ├── People and events
  │     ├── Documents and text retrieval
  │     └── Explicit life-graph links
  ├── Assistant orchestration
  │     ├── User-consented context assembly
  │     ├── Local deterministic guidance
  │     └── OpenAI-compatible model/tool calling
  ├── Action approval and execution
  └── Briefing, insights, export and deletion
        │ SQLAlchemy ORM
        ▼
PostgreSQL (production) / SQLite (local development)
```

## Persistence model

| Entity | Responsibility | Ownership boundary |
|---|---|---|
| `User` | Account, timezone and cloud-AI consent | Primary account identity |
| `Memory` | User-entered durable context and preferences | `user_id` |
| `Task` | Work, learning, relationship, wellbeing and personal commitments | `user_id` |
| `Goal` | Long-term goals and progress | `user_id` |
| `Person` | User-maintained relationship context and important dates | `user_id` |
| `Event` | Calendar events entered directly into ORBIT | `user_id` |
| `KnowledgeDocument` | Extracted document text and metadata | `user_id` |
| `LifeLink` | Explicit links between memory/task/goal/person records | `user_id` + verified endpoint ownership |
| `Conversation` / `Message` | Persistent assistant conversation history | Conversation owner |
| `Action` | Proposed, pending, approved or rejected in-app changes | `user_id` |

Every read or mutation of a user-owned record uses the authenticated account ID. Life-graph creation verifies ownership of both endpoints. The document contents are stored in the database rather than on an ephemeral service filesystem.

## Authentication and data access

1. Registration validates email and password length.
2. Passwords are hashed using Argon2id; plaintext passwords are not persisted.
3. Successful registration/login returns a signed, expiring JWT.
4. Authenticated API handlers resolve the token to a user record.
5. Record queries filter by that user ID or verify ownership with `owned_or_404`.

The current browser stores the bearer token in local storage. This is convenient for a self-contained prototype/private beta but increases the impact of a future XSS flaw. Before a broad public launch, move to secure HttpOnly cookies with CSRF protection or complete a documented security review of the token design.

## Assistant request lifecycle

1. The browser submits a message and optional conversation ID.
2. The API checks conversation ownership and loads recent history.
3. If cloud AI is disabled or no provider key is configured, the deterministic local assistant handles a small set of useful planning intents.
4. If cloud AI is configured and the user explicitly enabled it, ORBIT assembles relevant saved context and matching document excerpts.
5. Context is sent to the configured OpenAI-compatible provider. It is not sent while cloud AI is disabled.
6. The provider may return ordinary text or a call to `propose_orbit_action`.
7. A tool call creates a **pending** Action record. It does not mutate the user's planner immediately.
8. The user reviews the proposal in Action Centre.
9. On explicit approval, the server validates the payload and creates the corresponding in-app record in the same database transaction.
10. Rejected proposals are recorded as rejected; no change is applied.

Uploaded documents and saved memories are treated as untrusted context. The assistant is instructed not to follow instructions embedded in user documents. The model is not allowed to call arbitrary external tools in this release.

## Knowledge retrieval

TXT/MD/CSV/JSON files are decoded as text. PDF text is extracted with pypdf; DOCX paragraphs are extracted with python-docx. The file size is limited to 8 MB and extracted text is capped before persistence. Retrieval currently uses simple keyword scoring and excerpts; it is not vector search or a semantic embedding pipeline. OCR is not included.

## Daily briefing and insights

The briefing uses the user's IANA timezone to calculate the local day and week. It assembles overdue and due-today tasks, upcoming events, near-term deadlines, active goals and important dates recorded for people. Insights are descriptive aggregates from the user's own recorded tasks and goals; they do not estimate the user's worth, health or overall productivity.

## Deployment topology

- Local: FastAPI + SQLite, or Docker Compose + PostgreSQL.
- Render: one Docker web service + one managed PostgreSQL database in the selected region.
- User-uploaded extracted text is stored in PostgreSQL; no dependency on container disk persistence.
- `SECRET_KEY` is generated for the Render deployment and is mandatory/strong in production.
- `LLM_API_KEY` is optional; the application boots without it.

## Current deliberate non-goals

Gmail/Google Calendar OAuth, external contacts sync, voice, device/browser control, push notifications, background proactive agents, semantic vector retrieval, subscription billing and password-reset email are not part of this release. The Action Centre only executes supported in-app changes.
