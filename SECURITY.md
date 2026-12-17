# Security policy

## Supported release

The `main` branch represents the current supported application source. Deployments should use HTTPS, a unique `SECRET_KEY` of at least 32 random characters, a managed PostgreSQL database, and the latest reviewed dependencies.

## Reporting a vulnerability

Do not publish secrets or exploitable personal data in public issues. Contact the operator at [SECURITY CONTACT EMAIL] with a concise description, affected version, impact and safe reproduction steps. Replace this placeholder before public release.

## Current safeguards

- Argon2id password hashing.
- Expiring signed JWT authentication.
- User ownership checks on user-scoped records.
- Strict server-side input validation and upload size/type restrictions.
- Cloud-AI context transfer is disabled until an account holder opts in.
- User approval is required before in-app action proposals are applied.
- Standard browser security response headers.

## Known release gaps to review before a wide public launch

- Add distributed rate limiting and abuse monitoring to authentication, chat, search and upload endpoints before accepting unrestricted public registrations.
- Add email verification and a secure password-reset flow.
- Consider migrating bearer tokens from browser local storage to secure, HttpOnly cookies with CSRF protection.
- Add database migrations, automated backups and a tested restore procedure.
- Confirm at-rest encryption, network access controls and backup retention with the chosen hosting/database provider; local SQLite files are not application-encrypted.
- Add security scanning, dependency update automation and penetration testing.
- Configure provider-side AI privacy/retention settings and enforce per-user usage limits.
- Add operational audit logs, incident response and account-support processes.
