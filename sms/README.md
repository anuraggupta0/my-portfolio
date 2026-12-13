# CampusDesk — Student Management System

A responsive Flask application for managing student records and daily attendance. It is designed to be linked from the Projects section of the personal portfolio.

## Features in this first release
- Secure sign-in with password hashing and session management
- Role-based access for admin, teacher and student accounts
- Admin: create, edit, search and delete student records
- Admin: provision teacher accounts and student logins linked to student records
- Single administrator bootstrap via deployment environment variables; public registration is disabled
- Admin/teacher: mark attendance by date (Present, Absent, Late)
- Student: view their own profile and recent attendance
- CSRF protection on forms
- PostgreSQL in production via `DATABASE_URL` (SQLAlchemy uses the psycopg 3 driver); SQLite remains available only for local development

## Run locally
Requires Python 3.10+.

```bash
cd sms
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Set the initial admin credentials before starting the app.

PowerShell:
```powershell
$env:ADMIN_EMAIL="admin@example.com"
$env:ADMIN_PASSWORD="replace-with-a-strong-password"
$env:SECRET_KEY="replace-with-a-long-random-secret"
python app.py
```

macOS/Linux:
```bash
export ADMIN_EMAIL="admin@example.com"
export ADMIN_PASSWORD="replace-with-a-strong-password"
export SECRET_KEY="replace-with-a-long-random-secret"
python app.py
```

Open http://127.0.0.1:5000. The initial admin account is created from environment variables on startup. No default password is hard-coded.

## Deploy on Render
1. Create a PostgreSQL database on Render and copy its Internal Database URL.
2. Create a Web Service from this repository.
3. Set the service Root Directory to `sms`.
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn app:app`
6. Add environment variables: `SECRET_KEY` (random long value), `DATABASE_URL` (PostgreSQL URL), `ADMIN_EMAIL`, `ADMIN_PASSWORD` (at least 10 characters), and optionally `ADMIN_NAME`.
7. Deploy and verify `/health` returns JSON with status `ok`.

## Roles
- **Admin:** create and maintain student records, view dashboard, take attendance.
- **Teacher:** view student directory and take attendance.
- **Student:** view their own linked student record and attendance.

Only one administrator is bootstrapped from `ADMIN_EMAIL` and `ADMIN_PASSWORD`. The admin creates teacher accounts and student logins from the Accounts page. Student accounts use the email address on the selected student record. Use unique passwords of at least 10 characters and share credentials securely. There is no public registration.
