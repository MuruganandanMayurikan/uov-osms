# University of Vavuniya – Office Status Monitoring and Staff Availability System

A local academic demonstration application built with Python Django, HTML, CSS and JavaScript. SQLite is the default database, so MySQL is **not required** to run the sample on a laptop.

## Quick start on Windows (recommended)

1. Install Python 3.11–3.14 from https://www.python.org/downloads/ and enable the Python Launcher during setup.
2. Extract the complete ZIP into a normal folder (for example, `Desktop\UoV_OSMS`). Do not run it from inside the ZIP file.
3. Make sure the laptop has internet access for the first setup, because Django is installed from `requirements.txt`.
4. Double-click **`RUN_OSMS.bat`**. It creates a local virtual environment, installs dependencies, creates/updates the SQLite database, loads sample data and starts the website.
5. The browser opens at **http://127.0.0.1:8000/**. Keep the black terminal window open while using the application. Close it to stop the server.
6. On later launches, double-click **`START_OSMS.bat`**.

## Demo accounts

Run `py manage.py seed_demo` only in local development (`DEBUG=True`) to create sample accounts. The command is deliberately disabled in production (`DEBUG=False`). Do not publish local demo credentials or use them on a public website. For a public demonstration, create fresh accounts with strong passwords.

## Main pages

- `/` – office directory, office search and department/status filters
- `/register/` – student registration
- `/staff/register/` – staff registration; activates immediately without admin approval
- `/staff/login/` – staff login
- `/staff/` – staff dashboard
- `/staff/status/` – staff availability update
- `/office/<id>/` – office details and each staff member's saved status update date/time
- `/office-head/` – office head view
- `/administrator/` – administrator dashboard
- `/administrator/departments/` – department management
- `/django-admin/` – Django administration

## Included sample data

The database migrations create sample departments and offices. The `seed_demo` command creates local demo administrator, staff and student accounts. The command is safe to run more than once and does not reset existing passwords or delete existing data.

## Manual setup (VS Code terminal)

Open the folder containing `manage.py`, then run:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py manage.py migrate
py manage.py seed_demo
py manage.py runserver
```

If PowerShell blocks virtual-environment activation, skip the Activate command and use `.venv\Scripts\python.exe manage.py ...` instead.

## Database and portability

- SQLite database file: `db.sqlite3` (created automatically on first run).
- Keep `db.sqlite3` if you want to preserve local registrations and updates.
- The project does not require a separate MySQL server for the academic demonstration.
- To move the project to another laptop, close the server, copy the extracted project folder including `db.sqlite3`, then run `START_OSMS.bat` on the new laptop. If no `.venv` exists on the new laptop, run `RUN_OSMS.bat` instead.

## University logo

The official University of Vavuniya logo was not included in the supplied project files. To use the genuine logo, place the unmodified original image at `portal/static/portal/university-logo.png`. The interface will otherwise display the university name without substituting a recreated logo.

## Important academic-demo limitations

This is a local development/sample system, not a production deployment. Sample office information is illustrative and must be verified before being presented as official university information. The included demo credentials are intentionally simple for classroom testing. Do not expose this server to the public internet. Production use requires proper security review, strong secrets, HTTPS, backups, email configuration and verified role/permission policies.


## Deploying publicly
See [VERCEL_DEPLOYMENT.md](VERCEL_DEPLOYMENT.md) for GitHub, PostgreSQL, Vercel environment variables, migrations, and production testing. Do not expose the sample demo passwords on a public site.
