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
   Alternatively, execute this in the SQL Editor:

   ```sql
   CREATE EXTENSION IF NOT EXISTS vector;
   ```

5. Open **SQL Editor**.
6. Paste the complete contents of `backend/migrations/001_init.sql`.
7. Execute the SQL script.

Keep your database password private. URL-encode special characters in the password before placing it in the connection URI. For example, `@` becomes `%40`.

## 2. Install and Configure the Backend

Open PowerShell in the project root directory (the folder containing `backend`, `frontend`, and `docs`).

### Create the Python virtual environment

For a fresh installation:

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If you already have a virtual environment named `venv` instead of `.venv`, activate the existing one:

```powershell
.\venv\Scripts\Activate.ps1
```

Do not create a second environment unnecessarily.

### Configure environment variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env
notepad .env
```

Configure the following values in `backend/.env`:

```dotenv
DATABASE_URL=postgresql+psycopg://postgres.PROJECT_REF:URL_ENCODED_PASSWORD@aws-0-REGION.pooler.supabase.com:5432/postgres?sslmode=require

JWT_SECRET=REPLACE_WITH_A_RANDOM_SECRET_AT_LEAST_32_CHARACTERS

CORS_ORIGINS=http://localhost:3000

GEMINI_API_KEY=YOUR_GEMINI_API_KEY

GEMINI_MODEL=gemini-3.5-flash-lite

GEMINI_EMBEDDING_MODEL=gemini-embedding-001

EMBEDDING_DIMENSIONS=768
```

Replace the placeholders with your actual Supabase and Google AI credentials.

Use the exact Session Pooler hostname, project reference, and password provided by Supabase.

**Important:**
- Never commit `.env` to Git.
- Keep your JWT secret and API keys private.
- The embedding dimension must match the vector dimension defined in your database schema.
- The Gemini model name must be supported by your Google AI API account.

### Start the backend

Ensure the virtual environment is activated, then run:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

Check the backend:

- Health endpoint: http://localhost:8000/health
- API documentation: http://localhost:8000/docs

If PowerShell blocks virtual environment activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the virtual environment again.

## 3. Install and Configure the Frontend

Open a second PowerShell window and navigate to the project root.

```powershell
cd frontend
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

Open the application:

http://localhost:3000

Register a new account to begin using VerifyAI.

## 4. Run Automated Tests

### Backend tests

Open PowerShell in the `backend` directory and activate the virtual environment.

```powershell
pytest
```

### Frontend tests

Open PowerShell in the `frontend` directory.

```powershell
npm test
```

Run these commands if the corresponding test suites and scripts are configured in the project.

## 5. Stop the Development Servers

Press `Ctrl+C` in each PowerShell window running the backend or frontend.

Supabase remains hosted independently and does not need to be stopped.

## Troubleshooting

### Database connection error

Check the following:

- Confirm the Supabase Session Pooler connection URI is correct.
- Verify the database password is URL-encoded.
- Ensure the connection URI contains `sslmode=require`.
- Confirm the Supabase project is active.
- Check that the Session Pooler hostname resolves correctly.

You can test the network connection from PowerShell:

```powershell
Test-NetConnection aws-0-REGION.pooler.supabase.com -Port 5432
```

Replace the hostname with your actual Supabase Session Pooler hostname.

If `TcpTestSucceeded` is `True`, the network connection to the database port is working. If Python still reports a database error, check the connection URI, credentials, and SQLAlchemy configuration.

### Vector type missing

Make sure the `vector` extension is enabled:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

Then verify that `backend/migrations/001_init.sql` was executed successfully.

### CORS error

Ensure `CORS_ORIGINS` contains the exact frontend origin:

```dotenv
CORS_ORIGINS=http://localhost:3000
```

Restart FastAPI after modifying the configuration.

### Gemini API model error

Check the model configuration in `backend/.env`:

```dotenv
GEMINI_MODEL=gemini-3.5-flash-lite
```

Confirm that `GEMINI_API_KEY` is valid and that the model is available to your API account.

Restart FastAPI after changing the model name or API key.

### Frontend cannot reach the backend

Check `frontend/.env.local`:

```dotenv
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Make sure FastAPI is running on port 8000.

Restart Next.js after changing environment variables.

### VS Code cannot resolve FastAPI imports

Ensure VS Code uses the Python interpreter from your backend virtual environment.

For a `.venv` environment:

```text
backend\.venv\Scripts\python.exe
```

For a `venv` environment:

```text
backend\venv\Scripts\python.exe
```

In VS Code:

1. Press `Ctrl+Shift+P`.
2. Search for **Python: Select Interpreter**.
3. Select the interpreter inside your backend virtual environment.
4. Reload VS Code if the imports remain unresolved.
