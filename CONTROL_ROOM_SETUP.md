# Shared HALO Control Room setup
The code is implemented but NOT activated until a Supabase project is configured. Render remains a static site. No shared data is simulated or silently stored locally.

1. Create a separate Supabase project approved for this course. Do not use patient information.
2. Run supabase/schema.sql ONCE in a new project SQL editor.
3. Enable anonymous sign-ins in Authentication settings for learners. Enable CAPTCHA/abuse protection before public distribution; current client does not yet integrate a CAPTCHA challenge, so configure and test that before opening public enrollment. Limit public distribution during testing.
4. Create an email/password administrator in Authentication > Users. Do not enable public email sign-up for faculty. Insert its UUID into halo_admins using the final SQL comment. Never grant anonymous users administrator membership.
5. Edit control-config.js with project URL and public publishable/anon key only. NEVER put a service-role or secret key in GitHub.
6. Deploy. Open control-room.html and sign in. On a separate phone open questions.html; submit and reply, then wait up to 10 seconds.
7. Verify a second learner cannot read the first learner's questions, nonadmins cannot update questions/settings, closed offerings reject new questions, and replies persist after reload.
8. Test on actual Wi-Fi and review provider quotas, retention, exports, and institutional requirements before real course use.

Scope: private learner questions and one faculty reply per question, status filters, search, counts, announcements, open/close submissions, JSON export. No unrestricted group chat, notifications, read receipts, assigned rotation editor, archive UI, or clinical decision support. Public announcements are separate from private replies. Only current offering is shown. Learner identity is anonymous auth tied to browser storage, not verified enrollment. No participant roster is collected.
The existing legacy companion faculty demo remains browser-local and is not an administrative security boundary. Do not add confidential content there.
