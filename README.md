
# Agent Reliability Lab

**Agent Reliability Lab** is an AI agent evaluation, benchmarking, and observability platform. It helps developers evaluate agent responses against reusable datasets, inspect execution traces, measure reliability, detect regressions, and monitor benchmark quality over time.

The project includes a deterministic Mock Support Agent, a FastAPI backend, a React dashboard, and PostgreSQL persistence. It is designed to make agent quality measurable and reproducible without requiring a paid LLM provider.

## Live application

- **Frontend:** https://agent-reliability-lab-plum.vercel.app
- **Backend API:** https://agent-reliability-lab-api.onrender.com
- **API health:** https://agent-reliability-lab-api.onrender.com/api/health
- **API documentation:** https://agent-reliability-lab-api.onrender.com/docs

The deployed application uses Vercel for the frontend, Render for the backend API, and Neon PostgreSQL for persistent data storage.

## Features

### Agent registry and execution
- Discover registered agents.
- Execute agents with custom prompts.
- Store execution inputs, outputs, provider and model metadata, duration, status, and errors.
- Browse execution history and inspect individual runs.
- Handle sleeping backend instances with frontend health-check and retry behavior.

### Datasets and test cases
- Create, update, search, and organize test cases.
- Categorize test cases:
  - `accuracy`
  - `tool_usage`
  - `safety`
  - `instruction_following`
- Group test cases into reusable benchmark datasets.
- Run repeatable evaluations against selected datasets.

### Evaluation and benchmarking
- Run agent-driven evaluations against datasets.
- Evaluate outputs using:
  - `exact_match`
  - `keyword_match`
  - `similarity`
- Inspect expected and actual outputs for every test case.
- Review evaluator scores, thresholds, pass/fail outcomes, and explanations.
- Persist evaluation history and per-case results.

### Reliability and regression analysis
- Compare benchmark runs against comparable baselines.
- Identify improvements, unchanged results, regressions, and score degradations.
- Configure benchmark quality gates, including:
  - Minimum accuracy
  - Maximum regressions
  - Maximum score drops
  - Baseline requirement
- Determine whether a benchmark meets its release-readiness criteria.

### Observability and analytics
- Inspect execution lifecycle traces and chronological events.
- Monitor execution volume, completion rate, failures, and latency.
- Track evaluation accuracy and weighted case accuracy.
- Compare evaluator strategies and dataset performance.
- Review category-level reliability.
- Explore latency versus evaluation accuracy.
- Compare agent performance across recorded benchmark runs.

### Scheduled benchmarks
- Configure recurring benchmark schedules.
- Enable, pause, and manage scheduled evaluations.
- Track schedule execution history and quality-gate outcomes.
- Review schedules that require attention.

### Authentication and account controls
- Administrator login using environment-configured credentials.
- JWT access tokens and refresh tokens.
- Protected write operations using bearer-token authentication.
- Automatic access-token refresh in the frontend.
- Session expiration and sign-out handling.
- Profile and account settings, including theme and preferred landing page.

## Technology stack

| Layer | Technologies |
|---|---|
| Backend API | Python, FastAPI, Pydantic |
| Database and ORM | PostgreSQL, SQLite, SQLAlchemy |
| Database migrations | Alembic |
| Database driver | Psycopg 3 |
| Authentication | PyJWT, JWT bearer tokens |
| Frontend | React, JavaScript, Vite |
| Routing | React Router |
| API client | Axios |
| Data fetching | TanStack Query |
| Charts | Recharts |
| UI | Tailwind CSS, Framer Motion, Lucide React, Sonner |
| Testing | Pytest, HTTPX |
| Frontend hosting | Vercel |
| Backend hosting | Render |
| Database hosting | Neon PostgreSQL |

## Architecture

```text
Agent Reliability Lab
│
├── Frontend (React + Vite)
│   ├── Dashboard and analytics
│   ├── Agent registry and execution
│   ├── Dataset and test-case management
│   ├── Evaluation and benchmark reports
│   ├── Execution history and trace explorer
│   ├── Scheduled benchmarks
│   └── Authentication and account settings
│
├── Backend (FastAPI)
│   ├── Authentication and authorization
│   ├── Agent registry and execution services
│   ├── Dataset and test-case APIs
│   ├── Evaluation services
│   ├── Regression analysis and quality gates
│   ├── Execution and trace persistence
│   ├── Analytics and metrics
│   └── Scheduled benchmark services
│
└── Database
    ├── PostgreSQL (production)
    └── SQLite (local development and tests)
```

## Repository structure

```text
agent-reliability-lab/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── api/
│   │   ├── core/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── agents/
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── secure_main.py
│   │   ├── models.py
│   │   ├── scheduled_models.py
│   │   └── scheduler.py
|   |── migrations
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── lib/
│   │   ├── pages/
│   │   ├── App.jsx
│   │   └── main.jsx
│   └── package.json
├── tests/
├── backend/migrations/
├── alembic.ini
├── .env.example
└── README.md
```

## Local development

### Prerequisites

- Python 3.11+
- Node.js and npm
- Git
- PostgreSQL is optional for local development; SQLite can be used instead.

### 1. Clone the repository

```powershell
git clone https://github.com/NarendraReddy07/agent-reliability-lab.git
cd agent-reliability-lab
```

### 2. Configure the backend

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r backend/requirements.txt
```

Create your local environment file from the example:

```powershell
Copy-Item .env.example .env
```

Set the required authentication values in `.env`:

- `ADMIN_USERNAME`
- `ADMIN_PASSWORD`
- `JWT_SECRET_KEY` (at least 32 characters)

For SQLite local development, `DATABASE_URL` can be omitted if the application database module provides its SQLite default. For PostgreSQL, configure `DATABASE_URL`.

Never commit `.env` or expose its contents.

### 3. Start the backend

Run from the repository root:

```powershell
python -m uvicorn backend.app.secure_main:app --reload
```

Local backend endpoints:

- API root: `http://127.0.0.1:8000/`
- Health: `http://127.0.0.1:8000/api/health`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### 4. Start the frontend

Open another terminal:

```powershell
cd frontend
npm install
```

Create `frontend/.env` if you need to override the API base URL:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api
```

Start the development server:

```powershell
npm run dev
```

Open the local URL printed by Vite, normally `http://localhost:5173`.

### 5. Build the frontend

From the `frontend` directory:

```powershell
npm run build
```

To preview the production build locally:

```powershell
npm run preview
```

## Database migrations

Alembic manages database schema changes.

The migration configuration is in `alembic.ini`, and migration scripts are in `backend/migrations/versions/`.

For a configured PostgreSQL database:

```powershell
python -m alembic upgrade head
```

Check the current migration revision:

```powershell
python -m alembic current
```

Check whether model definitions and migration history are synchronized:

```powershell
python -m alembic check
```

For Neon, configure:
- `DATABASE_URL` with the pooled connection string for application traffic.
- `DATABASE_URL_UNPOOLED` with the direct connection string for migrations.

Do not run schema creation automatically in production. Set `AUTO_CREATE_TABLES=false` and apply migrations explicitly.

## Authentication

The application uses administrator authentication configured through environment variables.

The login endpoint issues:
- Access token: 30 minutes
- Refresh token: 7 days

Protected write requests require:

```http
Authorization: Bearer <access_token>
```

The frontend stores the current session tokens in `sessionStorage`, refreshes access tokens when appropriate, and clears the session when refresh fails.

Authentication endpoints:

| Endpoint | Purpose |
|---|---|
| `POST /api/auth/login` | Authenticate administrator |
| `POST /api/auth/refresh` | Issue a new access token |
| `GET /api/auth/me` | Return the authenticated administrator |

Use strong, unique production credentials and a randomly generated JWT signing secret. Do not put secrets in frontend environment variables.

## API overview

The interactive API documentation at `/docs` is the authoritative reference for route parameters and request/response schemas.

| Route group | Purpose |
|---|---|
| `/api/auth/` | Administrator authentication |
| `/api/health` | Backend and database health |
| `/api/agents/` | Agent registry and execution |
| `/api/datasets/` | Dataset management |
| `/api/test-cases/` | Test-case management |
| `/api/evaluations/` | Evaluation runs, results, and metrics |
| `/api/schedules/` | Scheduled benchmark management |

## Testing

Run the backend test suite from the repository root:

```powershell
python -m pytest tests -q
```

Run a focused Mock Support Agent test:

```powershell
python -m pytest tests/test_mock_agent.py -q
```

Build the frontend:

```powershell
cd frontend
npm run build
```

The completed local verification for this release included **81 passing backend tests** and a successful Vite production build.

## Production deployment

The application is deployed using:

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Backend API | Render |
| PostgreSQL database | Neon |

### Backend environment configuration

Configure the following variables in the backend hosting environment:

```env
DATABASE_URL=<pooled-postgresql-connection-string>
DATABASE_URL_UNPOOLED=<direct-postgresql-connection-string>
AUTO_CREATE_TABLES=false
ENABLE_SCHEDULER=false
ADMIN_USERNAME=<administrator-username>
ADMIN_PASSWORD=<strong-administrator-password>
JWT_SECRET_KEY=<random-secret-at-least-32-characters>
CORS_ALLOWED_ORIGINS=<deployed-frontend-origin>
```

The backend production entry point is:

```powershell
uvicorn backend.app.secure_main:app --host 0.0.0.0 --port 8000
```

Apply database migrations as a deployment/release step:

```powershell
python -m alembic upgrade head
```

### Frontend environment configuration

Set the frontend environment variable in Vercel:

```env
VITE_API_BASE_URL=https://agent-reliability-lab-api.onrender.com/api
```

Only public configuration belongs in frontend environment variables. Never expose database credentials, administrator passwords, or JWT signing secrets to the browser.

### Scheduled benchmark worker

The scheduler is disabled in the current production API configuration using `ENABLE_SCHEDULER=false`.

The scheduler loop currently runs inside the API application process when enabled. For production scheduling, use a dedicated worker or another single-instance execution arrangement. Do not enable the scheduler on multiple API instances without coordination, because the same due schedule could be processed more than once.

## Security and operational notes

- Keep `.env` files out of version control.
- Use HTTPS for deployed frontend and backend traffic.
- Use a strong administrator password and JWT secret.
- Keep database credentials exclusively in backend hosting configuration.
- Use Alembic migrations for production schema changes.
- Restrict CORS to the actual frontend origin.
- The current JWT refresh implementation is stateless. Token rotation and server-side session revocation are potential future hardening improvements.
- The included Mock Support Agent is deterministic and intended for evaluation workflow development, not as a customer-facing production support model.
- Render free instances may sleep after inactivity. The frontend health-check flow accounts for backend startup delays.

## Current project status

The core evaluation and observability platform is implemented and deployed.

Completed capabilities include:
- Agent execution and persistence
- Dataset and test-case management
- Evaluation strategies and benchmark reports
- Execution history and trace inspection
- Reliability analytics
- Regression comparison and quality gates
- JWT administrator authentication
- Scheduled benchmark management
- PostgreSQL persistence and Alembic migrations
- Production frontend and backend deployments

Potential future enhancements include:
- Additional real LLM/provider integrations
- More benchmark datasets and agent implementations
- Repeated-run consistency analysis
- Dedicated production scheduler worker
- Refresh-token rotation and revocation
- More advanced latency and reliability metrics

## License

MIT License
## Verified accounts and private workspaces

The account layer now supports open registration, one-time email verification links, Argon2 password hashing, short-lived access JWTs, rotating/revocable refresh sessions, password changes, and server-enforced workspace scoping. Dataset, test-case, evaluation, execution, and scheduled-benchmark records are assigned to the authenticated user. Scheduled benchmark execution restores the schedule owner's workspace context.

### Configure before migrating

Set these backend environment variables in the deployment environment (do not commit real values):

- `JWT_SECRET_KEY`: random secret with at least 32 characters.
- `ADMIN_USERNAME`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`: used once by the migration to preserve the existing administrator and assign legacy records to that account.
- `PUBLIC_APP_URL`: frontend base URL used in verification links.
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL`, `SMTP_USE_TLS`: SMTP delivery settings.

Run the database migration from the repository root after setting the environment variables:

```powershell
python -m pip install -r backend/requirements.txt
alembic upgrade head
```

Start the backend with `python -m uvicorn backend.app.secure_main:app --reload`. New accounts must verify their email before signing in. Existing legacy data is assigned to the migrated administrator account; new accounts start with empty, isolated workspaces.

Do not deploy the new frontend before the backend migration and SMTP configuration are ready. The frontend build can be run from `frontend` with `npm ci` followed by `npm run build`.

### Release hardening still required

This is the account/workspace foundation, not a claim that every item in the broader production checklist is complete. Before opening public registration on a production domain, add distributed login/registration rate limiting (shared across workers), password-reset UX and token flow, account deletion/export workflows, and operational email-delivery monitoring. The current backend exposes authenticated password change, but the settings screen has not yet been wired to it. Configure HTTPS at the hosting layer and review retention/privacy/legal notices before collecting real user data.


I am leaving the default login credentials here because Authentication got COSTLY. Use those if you want to try this or to explore.

Username / Email :- zoro.v.reddy@gmail.com
Password :- Marchipoya@69
