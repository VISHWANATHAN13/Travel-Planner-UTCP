# Travel Planner

A full-stack travel planner with a FastAPI backend and a React/Vite frontend. The backend stores users and conversations in a local SQLite database and supports OpenAI, Gemini, Groq, or Anthropic for trip-intent extraction.

## Prerequisites

- Python 3.11 or newer
- Node.js and npm (use a Node version supported by Vite 8)
- An API key for the selected LLM provider

The steps below use Windows PowerShell. Run the backend and frontend in separate terminals.

## 1. Set up the backend

From the project root, create and activate a virtual environment, then install the backend and development dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, allow it for the current terminal only and retry from the project root:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Then install the backend and development dependencies:

```powershell
Set-Location .\backend
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Create the backend environment file if it does not already exist:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Edit `backend/.env` before starting the API:

- Set `LLM_PROVIDER` to `openai`, `gemini`, `groq`, or `anthropic`.
- Provide either `LLM_API_KEY` or that provider's key (`OPENAI_API_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY`, or `ANTHROPIC_API_KEY`). The provider-specific key takes precedence if both are set.
- Replace `JWT_SECRET_KEY`, `ADMIN_EMAIL`, and `ADMIN_PASSWORD` with deployment-appropriate values. The configured admin account is created when the backend starts.
- Set `COOKIE_SECURE=false` for local HTTP development. Use `true` when serving the app over HTTPS.

The `.env.example` includes default model names for each provider; override the corresponding `*_MODEL` value if needed. Keep real credentials out of source control.

## 2. Start the backend

From the `backend` directory, with the virtual environment active:

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

On startup, the backend creates or updates `backend/travel_planner.db` automatically. Check the API at:

- Health: <http://localhost:8000/api/v1/health>
- Interactive API documentation: <http://127.0.0.1:8000/docs>
- UTCP manual: <http://localhost:8000/utcp>

## 3. Set up and start the frontend

Open a second PowerShell terminal at the project root, then change to the frontend directory:

```powershell
Set-Location .\frontend
npm ci
```

Create `frontend/.env` with the backend URL (the frontend reads this as `VITE_API_BASE_URL`):

```powershell
Set-Content -Path .env -Encoding Ascii -Value 'VITE_API_BASE_URL=http://localhost:8000/api/v1'
```

Start the development server:

```powershell
npm run dev
```

Open <http://localhost:5173>. The backend's local CORS configuration allows this origin; keep Vite on port 5173 for local development.

## Useful frontend commands

Run these from `frontend`:

```powershell
npm run build
npm run preview
```

## Notes

- The SQLite database is local to the backend; no separate database service is required for development.
- `.env` files are local configuration and are not tracked. Create and configure them separately in each deployment environment.
- The repository's `docker-compose.yml` is currently empty; use the manual backend and frontend steps above.
