# VerifyAI — Setup Instructions (Windows)

This guide explains how to run VerifyAI locally on Windows using PowerShell, FastAPI, Next.js, Supabase PostgreSQL, and Google Gemini. Docker is not required.

## Prerequisites

- Windows 10/11 and PowerShell
- Python 3.11+
- Node.js 20.9+ and npm
- A Supabase project with PostgreSQL and the `vector` extension enabled
- A Google Gemini API key

## 1. Configure PostgreSQL with Supabase

1. Create a project at [Supabase](https://supabase.com/).
2. Open **Project Settings → Database → Connection string**.
3. Select **Session Pooler** and copy the connection URI.
4. Open **Database → Extensions** and enable `vector`.

   Alternatively, execute:

   ```sql
   CREATE EXTENSION IF NOT EXISTS vector;
   ```

5. Open **SQL Editor → New query**.
6. Open `backend/migrations/001_init.sql` from your project.
7. Copy the complete SQL file into the SQL Editor and execute it.

This creates the VerifyAI tables and vector index.

If the SQL editor reports that `vector` is unavailable, enable the extension first and rerun the migration.

URL-encode special characters in your database password before adding it to the connection URI. For example:

- `@` → `%40`
- `#` → `%23`
- `/` → `%2F`

Use the Supabase Session Pooler connection string, not the browser URL.

## 2. Configure and Start the Backend

Open PowerShell in the extracted VerifyAI project folder containing `backend`, `frontend`, and `docs`.

### Create the Python virtual environment

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

If you already have a virtual environment named `venv`, activate that environment instead of creating another one:

```powershell
.\venv\Scripts\Activate.ps1
```

### Configure backend environment variables

In `backend/.env`, configure:

```dotenv
DATABASE_URL=postgresql+psycopg://postgres.PROJECT_REF:URL_ENCODED_PASSWORD@aws-0-REGION.pooler.supabase.com:5432/postgres?sslmode=require

JWT_SECRET=REPLACE_WITH_A_RANDOM_SECRET_AT_LEAST_32_CHARACTERS

CORS_ORIGINS=http://localhost:3000

GEMINI_API_KEY=YOUR_GEMINI_API_KEY

GEMINI_MODEL=gemini-3.5-flash-lite

GEMINI_EMBEDDING_MODEL=gemini-embedding-001

EMBEDDING_DIMENSIONS=768
```

Replace all placeholders with your actual credentials and Supabase connection information.

Important:
- Use the exact Session Pooler hostname and project reference from Supabase.
- Keep `.env` private and never commit it to Git.
- Ensure the embedding dimensions match the vector column in the database schema.
- The Gemini model must be available to your Google AI API account.

### Start FastAPI

With the virtual environment activated:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

Open:

- Health check: http://localhost:8000/health
- API documentation: http://localhost:8000/docs

Keep the backend PowerShell window open while using VerifyAI.

### PowerShell activation issue

If PowerShell blocks virtual environment activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the virtual environment again.

This changes the execution policy only for the current PowerShell process.

## 3. Configure and Start the Frontend

Open a second PowerShell window.

Navigate to the project root and then to the frontend directory:

```powershell
cd path\to\verifyai\frontend
npm install
Copy-Item .env.example .env.local
notepad .env.local
```

Set the API URL in `frontend/.env.local`:

```dotenv
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Start Next.js:

```powershell
npm run dev
```

Open:

http://localhost:3000

## 4. Create Test Accounts

### Create a normal user account

1. Open http://localhost:3000.
2. Navigate to `/register`.
3. Register using your own test email and password.

### Create a reviewer account

1. Open `backend/.env`.
2. Set:

   ```dotenv
   BOOTSTRAP_REVIEWER_EMAIL=reviewer.test@example.com
   ```

3. Restart the backend.
4. Register using the exact email configured in `BOOTSTRAP_REVIEWER_EMAIL`.
5. The account will receive the reviewer role during registration.
6. After the reviewer account has been created, clear `BOOTSTRAP_REVIEWER_EMAIL` and restart the backend.

Never leave reviewer bootstrap enabled in production.

No shared/default passwords or demo accounts are hardcoded into the project. Use your own test accounts and non-sensitive sample documents.

## 5. Run Automated Tests

### Frontend tests

From the `frontend` directory:

```powershell
npm install
npm test
```

### Backend tests

From the `backend` directory with the virtual environment activated:

```powershell
pytest
```

These commands require the corresponding test suites and scripts to be configured.

## 6. Troubleshooting

### Database connection error

Check:

- The Supabase Session Pooler URI.
- The database password and URL encoding.
- `sslmode=require`.
- The Supabase project status.
- The pooler hostname and port.

Test the network connection in PowerShell:

```powershell
Test-NetConnection aws-0-REGION.pooler.supabase.com -Port 5432
```

Replace the hostname with the actual Supabase hostname.

If `TcpTestSucceeded` is `True`, the network connection to the database port is working. If Python still reports an error, verify the connection URI, credentials, and SQLAlchemy configuration.

### Vector type missing

Enable the `vector` extension:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

Then rerun `backend/migrations/001_init.sql`.

### CORS error

Ensure the backend environment variable contains the exact frontend origin:

```dotenv
CORS_ORIGINS=http://localhost:3000
```

Restart FastAPI after modifying the configuration.

### Gemini API model error

Check the backend `.env`:

```dotenv
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
EMBEDDING_DIMENSIONS=768
```

Confirm that the Gemini API key is valid and the configured model is available to your account.

Restart FastAPI after changing the model or API key.

### Frontend cannot reach the backend

Check `frontend/.env.local`:

```dotenv
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Ensure FastAPI is running on port 8000. Restart Next.js after changing environment variables.

### VS Code cannot resolve FastAPI imports

Ensure VS Code uses the Python interpreter from your backend virtual environment.

For `.venv`:

```text
backend\.venv\Scripts\python.exe
```

For `venv`:

```text
backend\venv\Scripts\python.exe
```

In VS Code:

1. Press `Ctrl+Shift+P`.
2. Search for **Python: Select Interpreter**.
3. Select the interpreter inside your backend virtual environment.
4. Reload VS Code if the imports remain unresolved.

## 7. Stop the Development Servers

Press `Ctrl+C` in the PowerShell windows running FastAPI and Next.js.

Supabase remains hosted independently and does not need to be stopped.

## Additional Notes

- VerifyAI uses FastAPI, SQLAlchemy, psycopg, PostgreSQL, pgvector, Next.js, and Google Gemini.
- PostgreSQL stores application data and vector embeddings.
- The project does not use Prisma or Docker.
- Verification results are decision-support, not proof of truth. Confidence scores are model-estimated, not calibrated probabilities. Always inspect cited passages.
- Gemini free-tier access, quotas, model availability, and data-use terms may change. Refer to [Google Gemini API documentation](https://ai.google.dev/gemini-api/docs/pricing).
