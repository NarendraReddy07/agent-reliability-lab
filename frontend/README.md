# Agent Reliability Lab - Frontend

React and Vite frontend for Agent Reliability Lab, an AI agent evaluation, benchmarking, and observability platform.

## Technology

- React
- Vite
- React Router
- Axios
- TanStack Query
- Recharts
- Tailwind CSS
- Framer Motion
- Lucide React
- Sonner

## Setup

From this directory:

```bash
npm install
```

Create a `.env` file if you need to configure a non-default backend URL:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api
```

Start the development server:

```bash
npm run dev
```

## Available scripts

| Command | Purpose |
|---|---|
| `npm run dev` | Start the Vite development server |
| `npm run build` | Create the production build |
| `npm run preview` | Preview the production build locally |
| `npm run lint` | Run Oxlint |

## Production configuration

Set the following environment variable in the frontend hosting platform:

```env
VITE_API_BASE_URL=https://agent-reliability-lab-api.onrender.com/api
```

The frontend is deployed on Vercel. The backend API is hosted separately on Render.

Only public API configuration belongs in frontend environment variables. Never place database credentials, administrator passwords, or JWT signing secrets in frontend code or environment variables.

## Main application areas

- Overview dashboard
- Agent registry and execution
- Dataset and test-case management
- Evaluations and benchmark reports
- Analytics and reliability metrics
- Execution history
- Trace explorer
- Scheduled benchmarks
- Profile and account settings

## Build verification

```bash
npm run build
```