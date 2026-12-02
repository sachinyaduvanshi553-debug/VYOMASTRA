# VYOMASTRA — Installation & Startup Guide

## Prerequisites
- Python 3.11+
- Node.js 20+ (verified with v24.11.1) & npm
- Optional (for production DB/cache): Docker + Docker Compose (PostgreSQL 16 + PostGIS + Redis 7)

## Environment Configuration
Copy `.env.example` to `.env` if you need custom settings or external API keys:
```powershell
Copy-Item .env.example .env
```
By default, the backend uses local SQLite (`sqlite:///./vyomastra.db`) so it runs immediately without PostgreSQL installed.

## Backend Setup & Run
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Frontend Setup & Run
```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173 in your browser.
