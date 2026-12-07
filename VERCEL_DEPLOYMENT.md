# Deploy UoV OSMS to GitHub + Vercel (public repository)

## Important before publishing
This is an academic demonstration project. Do not publish real student/staff personal data.
Do not commit `.env`, `db.sqlite3`, passwords, or production secret keys. `.gitignore` excludes these.
The application currently includes a local `seed_demo` command and demo credentials in the README.
Do not run that command against a public production database with its default passwords. Create
fresh accounts and strong passwords for the public demo, or remove/disable demo accounts first.

## 1. Create a hosted PostgreSQL database
Vercel Functions are serverless; the SQLite file in the deployment bundle is not a persistent
shared database. Create a PostgreSQL database with a provider such as Neon or Supabase and copy
its PostgreSQL connection URL. Use the provider's pooled/SSL connection URL where available.

## 2. Push this folder to a PUBLIC GitHub repository
Create a repository named `uov-osms`. In VS Code, open this folder (the one containing `manage.py`)
and run:

```bash
git init
git add .
git status
git commit -m "Prepare UoV OSMS for Vercel deployment"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/uov-osms.git
git push -u origin main
```

Before `git add .`, verify that `.env`, `db.sqlite3`, `.venv`, and personal data are not present.
If GitHub says a remote already exists, use `git remote set-url origin https://github.com/YOUR_GITHUB_USERNAME/uov-osms.git`.

## 3. Import the repository into Vercel
1. Sign in at https://vercel.com using GitHub.
2. Choose Add New -> Project.
3. Import `uov-osms`.
4. Keep the project root at the repository root (the folder containing `manage.py`).
5. Let Vercel detect Django/Python. The current Vercel Django integration detects `manage.py`;
   do not add a custom `vercel.json` unless Vercel's current build log specifically asks for one.
6. Deploy after adding the environment variables below.

## 4. Add Vercel Environment Variables
In Vercel -> Project -> Settings -> Environment Variables, add these for Production
(and Preview too if you want preview deployments):

- `SECRET_KEY`: a newly generated long random Django secret (never use the fallback/local value).
- `DEBUG`: `False`
- `ALLOWED_HOSTS`: `.vercel.app`
- `CSRF_TRUSTED_ORIGINS`: `https://YOUR-PROJECT.vercel.app`
- `DATABASE_URL`: your hosted PostgreSQL connection string.
- `DB_SSL_REQUIRE`: `True`

Replace `YOUR-PROJECT` with the Vercel project domain shown after the first deployment.
If you connect a custom domain later, add its host to `ALLOWED_HOSTS` and its `https://` origin
to `CSRF_TRUSTED_ORIGINS`.

Generate a secret locally with:
```bash
py -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## 5. Database migrations
After the environment variables are configured, run migrations against the hosted PostgreSQL
database. One straightforward method is to temporarily create a local `.env` file containing
the same `DATABASE_URL` and a safe `SECRET_KEY`, then run:

```bash
py -m pip install -r requirements.txt
py manage.py migrate
```

Do not commit `.env`. This creates the tables and applies the included sample department/office
migrations. For a production deployment, run migrations as a controlled release step, not on
every web request.

## 6. Create safe demonstration accounts
Create an administrator with a strong password using:
```bash
py manage.py createsuperuser
```
This command uses the database URL in your local `.env`, so it creates the superuser in the
hosted database if `DATABASE_URL` points there.

Create Student and Staff accounts through the registration pages. Staff accounts activate
immediately in this sample app. Do not use the sample README passwords on a public website.
If you need demo accounts, create new ones with unique strong passwords and share them privately
with your lecturer.

## 7. Redeploy and test
Push any code changes to GitHub; Vercel automatically creates a deployment from connected Git.
Test these pages on the Vercel URL:
- `/` (login/office directory)
- `/register/`
- `/staff/register/`
- `/staff/login/`
- `/staff/`
- `/staff/status/`
- `/administrator/`
- `/administrator/departments/`
- `/django-admin/`

Test registration, login/logout, search, department-office selection, status updates, timestamps,
and refresh the page to confirm records persist in PostgreSQL.

## Troubleshooting
- `DisallowedHost`: add the exact Vercel hostname to `ALLOWED_HOSTS`.
- CSRF verification failed: add the exact `https://...vercel.app` origin to `CSRF_TRUSTED_ORIGINS`.
- Database connection error: verify `DATABASE_URL`, SSL setting, and provider allow-list/pooling.
- Static CSS missing: inspect Vercel build logs and ensure `STATIC_ROOT` exists and collectstatic
  completes; Vercel's Django integration serves collected static assets via its CDN.
- `no such table`: migrations have not been applied to the hosted database; run `py manage.py migrate`
  with the production `DATABASE_URL`.

## Current limitations to understand
- This project is adapted for Vercel deployment but has not been deployed to your accounts.
- Vercel does not create a PostgreSQL database automatically; you must provision and connect one.
- Vercel does not create GitHub repositories or set account secrets on your behalf.
- The official University of Vavuniya logo was not present in the supplied ZIP; add the original,
  unmodified logo at `portal/static/portal/university-logo.png` before deployment if required.
- Verify the complete live workflow before giving the public URL to your lecturer.
