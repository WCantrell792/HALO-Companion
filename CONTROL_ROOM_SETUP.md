# Render-only HALO shared support
Supabase is no longer used. One Python process shares temporary in-memory questions across phones. ALL questions, replies, announcements and open/close settings reset on process restart, sleep/recycle or deployment. Export regularly. No patient information.

Existing Render Static Site cannot execute Python. Create a NEW free Python Web Service from this repository, leaving the old static site available until verified.
Build: pip install -r requirements.txt
Start: gunicorn --workers 1 --threads 8 --bind 0.0.0.0:$PORT app:app
Set SECRET_KEY to a long random secret and ADMIN_PASSWORD to a strong unique password in Render Environment. Do not commit or send these secrets. Blueprint render.yaml also supplies these settings. One worker only; multiple workers do not share memory.
Use the NEW service URL for both learners and administrators. Old static site URL cannot run the APIs.
Administrator: /control-room.html ; learner: /questions.html.
No Supabase setup required. Login uses the Render ADMIN_PASSWORD, not email.
Server-side cookie sessions, CSRF validation, private learner ownership filtering, admin-only reply/announcement/export/settings routes, login throttling, per-session question limits, bounded input and explicit static-file allowlist are included.
No unrestricted group chat, notifications, participant roster, verified enrollment, archival storage or multi-admin roles. Do not distribute broadly before testing. Existing legacy demo pages are not protected faculty workspaces.
Acceptance: submit from one browser, reply from another; verify another learner cannot see the question; close submissions; publish announcement; export; restart and confirm data-loss warning.
