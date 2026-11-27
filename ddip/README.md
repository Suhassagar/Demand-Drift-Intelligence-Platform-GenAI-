# DDIP Application

This directory contains the complete DDIP application:

- `backend/` - FastAPI API, SQLAlchemy models, anomaly detection, forecasting, Gemini agents, monitoring pipeline, and notification simulation
- `frontend/` - Next.js executive dashboard and investigation interface

## Project Summary

DDIP detects demand drift, investigates the likely business causes, estimates revenue at risk, generates recovery scenarios, schedules monitoring, and presents findings through role-oriented dashboards and AI-assisted chat.

## Quick Start

From this directory, start the backend:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn main:app --port 8002
```

Set `GEMINI_API_KEY` in `backend/.env` for live Gemini responses. If omitted, the application uses mock analysis.

In another terminal, start the frontend:

```powershell
cd frontend
npm install
Copy-Item .env.example .env.local
npm run dev -- --port 3001
```

Open `http://localhost:3001`. API documentation is available at `http://localhost:8002/docs`.

For architecture, features, API routes, demo setup, MVP limitations, and deployment security guidance, see the [repository root README](../README.md).

