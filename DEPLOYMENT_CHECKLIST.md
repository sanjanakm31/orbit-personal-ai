# ORBIT Deployment Checklist

## Before creating infrastructure

- [ ] Create a new GitHub repository (do not place ORBIT inside an unrelated project repository).
- [ ] Push the complete project, including `render.yaml` and `Dockerfile`.
- [ ] Verify `.env`, database files, API keys and credentials are not committed.
- [ ] Review `render.yaml` resource plan and region.
- [ ] Decide whether paid always-on compute and PostgreSQL costs are acceptable.

## Render setup

- [ ] Create a Blueprint from the repository.
- [ ] Review the proposed web service and PostgreSQL database before applying the plan.
- [ ] Confirm both resources are in Singapore (or change the region before creating them).
- [ ] Ensure `SECRET_KEY` is generated and at least 32 random characters.
- [ ] Set `LLM_API_KEY` only if cloud AI is intended; it is optional for application startup.
- [ ] Confirm `LLM_BASE_URL` and `LLM_MODEL` match the provider.
- [ ] Deploy and check `/health` and `/docs`.
- [ ] Register a test account and exercise the core workflows.

## Administrator console setup

- [ ] Register the owner account before assigning administrator access.
- [ ] Set `ORBIT_ADMIN_EMAIL` in Render to the exact email of that existing account.
- [ ] Redeploy/restart the service, then sign out and sign back in as the owner.
- [ ] Confirm the Admin console appears only for the configured administrator.
- [ ] Confirm ordinary users receive HTTP 403 from `/api/admin/*`.
- [ ] Confirm the admin user list exposes account metadata only, not personal memories, conversations or document contents.
- [ ] Test suspend/reactivate on a disposable test account and verify a suspended session is rejected.

## Pre-beta verification

- [ ] Test registration, login, password change, logout and account deletion.
- [ ] Create, complete and delete tasks.
- [ ] Create goals, people and calendar events.
- [ ] Save, pin, retrieve and delete memories.
- [ ] Upload, search, preview and delete sample documents.
- [ ] Confirm a second account cannot access the first account's records.
- [ ] Confirm AI proposals remain pending until explicitly approved.
- [ ] Confirm cloud AI is opt-in and test the configured provider with non-sensitive test data.
- [ ] Test JSON export and inspect that it contains expected data.
- [ ] Confirm the database persists across a service redeploy.

## Required before a broad public launch

- [ ] Replace the privacy and terms templates with documents reviewed for the operator's jurisdiction and actual vendors/data flows.
- [ ] Set a real privacy/security contact and support route.
- [ ] Add email verification and account recovery.
- [ ] Add distributed rate limiting, abuse prevention and user usage quotas.
- [ ] Move tokens to secure HttpOnly cookies with CSRF protection or complete a security review of the selected auth design.
- [ ] Add schema migrations, automated backups and verify a restore.
- [ ] Configure retention/deletion handling for backups and AI-provider logs.
- [ ] Run dependency and container scans and arrange an independent security review.
- [ ] Monitor service health, errors, database capacity and AI spending.
- [ ] Confirm age policy, jurisdictional privacy obligations and incident response process.

## Pricing note

The supplied Render Blueprint uses the smallest paid always-on web plan and the smallest paid PostgreSQL plan, not a free expiring database. Render currently lists these at approximately US$7/month and US$6/month respectively, before taxes, bandwidth, AI provider usage or changes to plan pricing. Verify the actual total in the Render dashboard before approving the Blueprint.
