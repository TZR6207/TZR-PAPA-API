# TZR PAPA API — Admin + Docs + Tester

Preserves GET `/`, `/health`, and protected `/profile`.
Adds `/admin/login`, `/admin` (create/revoke/restore API keys), `/docs`,
`/test`, and `/api/status`.

Render settings:
- Build: `pip install -r requirements.txt`
- Start: `gunicorn main:app`
- Environment: `ADMIN_PASSWORD` (strong private password), `SECRET_KEY`
  (random secret), and optional `API_KEY` (existing master key).

Never commit secrets to GitHub. Use Render's Generate button for SECRET_KEY.
Managed keys are stored in SQLite. Render free filesystems are ephemeral;
keys may reset after restart/redeploy unless a persistent disk is attached.
`/profile` is only an authentication test; it does not fetch game/player data.
