# Reimbursement Management System

[![Backend: FastAPI](https://img.shields.io/badge/backend-FastAPI-009688)](backend/app/main.py)
[![Frontend: React + Vite](https://img.shields.io/badge/frontend-React%20%2B%20Vite-1f6feb)](frontend/src/App.jsx)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue)](backend/requirements.txt)
[![Node 20+](https://img.shields.io/badge/node-20%2B-3c873a)](frontend/package.json)

Multi-tenant expense reimbursement platform with role-based workflows for employees, managers, and admins. The system supports receipt upload, OCR-assisted data extraction, multi-step approvals, auditability, and admin analytics.

## Table of Contents

- [What This Project Does](#what-this-project-does)
- [Why This Project Is Useful](#why-this-project-is-useful)
- [Architecture](#architecture)
- [How to Get Started](#how-to-get-started)
- [Usage Examples](#usage-examples)
- [Where to Get Help](#where-to-get-help)
- [Who Maintains and Contributes](#who-maintains-and-contributes)

## What This Project Does

This repository contains two applications:

- `backend`: FastAPI + SQLAlchemy service for authentication, expenses, approvals, OCR integration, and admin analytics.
- `frontend`: React + Vite single-page app with role-based dashboards and workflows.

Core domain capabilities:

- Company onboarding and admin account signup
- Login with OTP verification flow
- Employee expense creation and receipt upload
- Manager/admin approval queue
- Admin rule management, audit trail, and system monitoring
- OCR receipt parsing and currency helper endpoints

## Why This Project Is Useful

- Speeds up reimbursement operations with structured workflows.
- Improves data quality using OCR-assisted receipt extraction.
- Supports compliance through audit logs and admin oversight.
- Scales across teams via multi-tenant architecture and role-based access.
- Gives finance/admin users visibility through analytics endpoints and dashboards.

## Architecture

```text
frontend (React + Vite)
  -> calls backend REST APIs at /api/*
backend (FastAPI + SQLAlchemy)
  -> PostgreSQL (via DATABASE_URL)
  -> optional external OCR provider (Sarvam AI)
  -> optional SMTP provider (OTP/invite/password flows)
```

Important paths:

- [backend/app/main.py](backend/app/main.py)
- [backend/app/routers](backend/app/routers)
- [backend/migrations](backend/migrations)
- [frontend/src/pages](frontend/src/pages)
- [docker-compose.yml](docker-compose.yml)

## How to Get Started

### Prerequisites

- Python 3.11+
- Node.js 20+ and npm
- PostgreSQL database (or hosted Postgres)
- Optional: Docker + Docker Compose

### 1) Clone and enter the repository

```bash
git clone <your-repo-url>
cd Odoo-rm
```

### 2) Backend setup

```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

Create `backend/.env` with at least:

```env
DATABASE_URL=postgresql://<user>:<password>@<host>:5432/<db>?sslmode=require
JWT_SECRET_KEY=<strong-random-secret>
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

OCR_API_KEY=<optional>
SMTP_HOST=<optional>
SMTP_PORT=587
SMTP_USER=<optional>
SMTP_PASSWORD=<optional>
SMTP_FROM=noreply@example.com

UPLOAD_DIR=./uploads
```

Run backend:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 3) Frontend setup

```bash
cd ../frontend
npm ci
npm run dev
```

App will be available at:

- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000`
- FastAPI docs: `http://localhost:8000/docs`

### 4) Run with Docker Compose (alternative)

From repository root:

```bash
docker compose up --build
```

Then open:

- Frontend: `http://localhost:3000`
- Backend health: `http://localhost:8000/api/health`

## Usage Examples

### Health check

```bash
curl http://localhost:8000/api/health
```

### Signup a company admin

```bash
curl -X POST http://localhost:8000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "company_name":"Acme Inc",
    "admin_name":"Jane Admin",
    "email":"admin@acme.com",
    "password":"StrongPassword123!",
    "confirm_password":"StrongPassword123!",
    "base_currency":"INR"
  }'
```

### Sign in (OTP-aware flow)

```bash
curl -X POST http://localhost:8000/api/auth/signin \
  -H "Content-Type: application/json" \
  -d '{
    "email":"admin@acme.com",
    "password":"StrongPassword123!"
  }'
```

If `requires_otp` is `true`, call `/api/auth/verify-otp` with the `session_token` from sign-in response.

## Where to Get Help

- API reference (interactive): `http://localhost:8000/docs`
- Health endpoint: `http://localhost:8000/api/health`
- Key implementation areas:
  - Backend routes: [backend/app/routers](backend/app/routers)
  - Frontend pages: [frontend/src/pages](frontend/src/pages)
  - Services layer: [backend/app/services](backend/app/services)

For bugs or feature requests, open an issue in your repository host (GitHub/GitLab/Bitbucket) with reproduction steps and environment details.

## Who Maintains and Contributes

Current contributors (from recent git history) include:

- Unmesh
- var-ad
- Vaishnavi Borkar

### Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for contributor workflow and pull request expectations.

### Maintainer notes

- Keep secrets out of version control.
- Prefer adding schema changes to [backend/migrations](backend/migrations).
- Validate role-based flows (employee/manager/admin) during review.
