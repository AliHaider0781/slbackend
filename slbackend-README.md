<!-- markdownlint-disable MD033 -->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AliHaider0781/Shortly/main/public/assets/shortly-logo-white.png" />
  <img src="https://raw.githubusercontent.com/AliHaider0781/Shortly/main/public/assets/shortly-logo.png" alt="Shortly logo" width="140" />
</picture>

# Shortly: Backend

<h3>The API behind Shortly: link creation, redirects, ownership, and click analytics.</h3>

A FastAPI service that creates short links, redirects visitors, records every click, and serves per-user link and analytics data to the React frontend.<br />
This repository is the **backend**. The frontend lives in the [Shortly repo](https://github.com/AliHaider0781/Shortly).

[**Live Application**](https://shortly-frontend-rose.vercel.app) · [**API Docs**](https://shortly-backend-phi.vercel.app/docs) · [**Frontend Repository**](https://github.com/AliHaider0781/Shortly) · [**Report a Bug**](https://github.com/AliHaider0781/slbackend/issues)

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/Neon_PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Clerk](https://img.shields.io/badge/Clerk_Auth-6C47FF?style=for-the-badge&logo=clerk&logoColor=white)
![Docker](https://img.shields.io/badge/Docker_Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Sentry](https://img.shields.io/badge/Sentry-362D59?style=for-the-badge&logo=sentry&logoColor=white)
![Vercel](https://img.shields.io/badge/Deployed_on_Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)

</div>

---

## At a Glance

- **A complete API, not a CRUD demo.** Create, list, redirect, delete, and analyze links, all scoped to the authenticated user.
- **Ownership enforced server-side.** Every link belongs to a user, and the API verifies the Clerk token before returning or deleting anything.
- **Click tracking built in.** Each redirect is recorded with referrer, user agent, and timestamp, and powers the frontend's analytics.
- **Real database workflow.** Alembic migrations, a local Docker Compose database for development, and serverless Postgres (Neon) in production.

## Contents

[API Reference](#api-reference) · [Engineering Highlights](#engineering-highlights) · [Architecture](#architecture) · [Tech Stack](#tech-stack) · [Project Structure](#project-structure) · [Getting Started](#getting-started) · [Deployment](#deployment) · [Project Status](#project-status) · [Author](#author)

---

## API Reference

| Method   | Endpoint        | Auth     | Description                                                            |
| -------- | --------------- | -------- | ---------------------------------------------------------------------- |
| `POST`   | `/links`        | Required | Create a short link for the signed-in user. Returns `201`.             |
| `GET`    | `/links`        | Required | List the signed-in user's links.                                       |
| `GET`    | `/stats/{code}` | Required | Click statistics and click records for one of the user's links.        |
| `DELETE` | `/links/{code}` | Required | Delete one of the user's links. Its click records are removed with it. |
| `GET`    | `/{code}`       | Public   | Redirect to the original URL and record the click.                     |

Protected endpoints require a valid Clerk session token and reject requests without one, so try them through the [live application](https://shortly-frontend-rose.vercel.app), which handles sign-in. The public redirect endpoint works directly: open any short link.

The full API reference is published as Swagger UI at [`/docs`](https://shortly-backend-phi.vercel.app/docs), and locally at `http://127.0.0.1:8001/docs`.

---

## Engineering Highlights

The decisions behind the code, not just the endpoints.

| Area                               | Approach                                                                                                                                                                                                                     |
| ---------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Ownership and authorization**    | Links are tied to a Clerk user ID, and a migration made that column required so no link can exist without an owner. The API checks the verified token on protected routes, so one user can't read or delete another's links. |
| **Secure short codes**             | Codes are generated with Python's `secrets` module rather than `random`, so they are cryptographically unpredictable and can't be enumerated by guessing.                                                                    |
| **Click analytics at the source**  | Every redirect writes a click record (referrer, user agent, timestamp). The frontend turns these into the seven-day chart, per-link drill-down, and recent activity feed.                                                    |
| **Data integrity**                 | Deleting a link cascades to its click records at the database level, so there are no orphaned rows.                                                                                                                          |
| **Versioned schema**               | Alembic migrations track every schema change, from the first link table through user ownership, click tracking, and cascade deletes.                                                                                         |
| **Fail-fast configuration**        | The app refuses to start if `CLERK_SECRET_KEY` or `FRONTEND_ORIGIN` is missing, instead of failing later on the first request.                                                                                               |
| **Restricted cross-origin access** | CORS is limited to the configured `FRONTEND_ORIGIN` instead of allowing every origin, and the same origin is passed to Clerk as an authorized party, so session tokens are only accepted from the Shortly frontend.          |
| **Error monitoring**               | Sentry is wired in through `SENTRY_DSN`, so backend failures in production are captured instead of going unnoticed.                                                                                                          |
| **Secrets stay out of git**        | Credentials are read from environment variables. `.env` is git-ignored and only `.env.example` is committed.                                                                                                                 |
| **Reproducible environment**       | Dependencies are locked with `uv`, the Python version is pinned, and Docker Compose starts a matching local Postgres in one command.                                                                                         |

---

## Architecture

```mermaid
flowchart LR
    V([Visitor]) -->|"GET /code"| B
    U([Signed-in user]) --> F["React frontend<br/>(Shortly repo)"]
    F <-->|"sign-in and session token"| C["Clerk"]
    F -->|"authenticated REST requests"| B["FastAPI backend<br/>Vercel"]
    B -->|"verify token"| C
    B --> D[("Neon PostgreSQL")]
```

**Two flows share one service:**

- **Redirect (public):** a visitor opens a short link, the API looks up the code, records the click, and redirects to the original URL.
- **Management (authenticated):** the frontend sends the user's Clerk session token. The API verifies it, scopes every query to that user, and returns links and analytics.

### Data model

- **Links:** the original URL, a unique short code, the owner's Clerk user ID, and a creation timestamp.
- **Clicks:** a reference to the link, the referrer, the user agent, and a timestamp. Clicks are deleted automatically when their link is deleted.

---

## Tech Stack

| Technology               | Role                                                  |
| ------------------------ | ----------------------------------------------------- |
| **Python**               | Language (version pinned in `.python-version`)        |
| **FastAPI**              | API framework and automatic OpenAPI docs              |
| **PostgreSQL 17**        | Primary database (Docker locally, Neon in production) |
| **psycopg 3**            | PostgreSQL driver                                     |
| **SQLAlchemy / Alembic** | Data layer and schema migrations                      |
| **Clerk**                | Authentication and session token verification         |
| **uv**                   | Dependency management and lockfile                    |
| **Docker Compose**       | Local PostgreSQL 17 with a persistent volume          |
| **Make**                 | Shortcuts for common tasks (see `Makefile`)           |
| **Sentry**               | Backend error monitoring                              |
| **Vercel**               | Backend hosting                                       |

---

## Project Structure

```text
slbackend/
├── src/
│   ├── shortlink/
│   │   ├── __init__.py
│   │   └── main.py             # FastAPI app and routes
│   └── database/
│       ├── __init__.py
│       ├── db.py               # Database connection setup
│       └── models.py           # Link and click models
├── migrations/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/               # Alembic revisions
├── alembic.ini
├── compose.yaml                # Local PostgreSQL 17 (Docker)
├── Makefile
├── pyproject.toml
├── uv.lock
└── .python-version
```

---

## Getting Started

### Prerequisites

- [uv](https://docs.astral.sh/uv/) (installs the pinned Python version automatically)
- Docker, for the local database
- A [Clerk](https://clerk.com) application

### Setup

```bash
# 1. Clone
git clone https://github.com/AliHaider0781/slbackend.git
cd slbackend

# 2. Install dependencies
uv sync

# 3. Configure environment (see below)
cp .env.example .env

# 4. Start the local PostgreSQL 17 database (uses the POSTGRES_* values from .env)
docker compose up -d

# 5. Apply database migrations
uv run alembic upgrade head

# 6. Run the API on port 8001
uv run uvicorn shortlink.main:app --reload --port 8001
```

Local data is kept in a named Docker volume (`shortlink_data`), so it survives restarts. `docker compose down` stops the database, and `docker compose down -v` also deletes its data. The `POSTGRES_*` values are applied only when the volume is first created, so to change them later, remove the volume and start again.

The API is now available at `http://127.0.0.1:8001`, with interactive docs at `/docs`. Point the frontend's `VITE_API_BASE_URL` at this address.

### Environment variables

Copy `.env.example` to `.env` and fill in your values:

| Variable                                                             | Description                                                                                                                                        |
| -------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `POSTGRES_PORT` | Credentials and host port for the local Docker Compose database. `POSTGRES_PORT` must match the port in `DATABASE_URL`.                            |
| `DATABASE_URL`                                                       | Connection string the app uses, e.g. `postgresql+psycopg://user:password@localhost:5433/dbname` (a Neon URL in production)                         |
| `FRONTEND_ORIGIN`                                                    | **Required.** URL of the frontend, e.g. `http://localhost:5173`. Used for CORS and as Clerk's authorized party. The app will not start without it. |
| `CLERK_SECRET_KEY`                                                   | Clerk **secret** key, used server-side to verify session tokens. The app will not start without it.                                                |
| `SENTRY_DSN`                                                         | Sentry project DSN for backend error monitoring (optional locally)                                                                                 |

> Never commit `.env`. Only `.env.example`, with placeholder values, belongs in version control.

---

## Deployment

The backend is deployed on **Vercel** and connects to a **Neon** serverless PostgreSQL database. The frontend is deployed separately.

- Production secrets (`CLERK_SECRET_KEY`, the Neon `DATABASE_URL`, `SENTRY_DSN`) live only in Vercel's environment settings, and `FRONTEND_ORIGIN` points at the deployed frontend.
- Schema changes are applied with Alembic migrations.

**Production API:** [shortly-backend-phi.vercel.app](https://shortly-backend-phi.vercel.app)

---

## Project Status

- ✅ Link creation, listing, redirect, and deletion
- ✅ Click tracking with referrer and user agent
- ✅ Clerk token verification with per-user ownership
- ✅ Alembic migrations, including cascade deletes
- ✅ Deployed on Vercel with Neon PostgreSQL, connected to the live frontend

**Known limitation:** the live deployment uses a Clerk _Development_ instance. A Clerk _Production_ instance requires a custom domain, which is the next planned step.

### Roadmap

- [ ] Custom domain and Clerk Production instance
- [ ] Automated tests for the API endpoints and ownership rules

---

## Related Project

**[Shortly Frontend](https://github.com/AliHaider0781/Shortly)** is built with React 19, Vite, and Tailwind CSS. It provides the dashboard, link management, and analytics interface on top of this API.

---

## Author

<div align="center">

**Ali Haider** · Full-Stack Developer

I build complete, deployed applications and care about clean architecture and a polished user experience.

[![GitHub](https://img.shields.io/badge/GitHub-AliHaider0781-181717?style=for-the-badge&logo=github)](https://github.com/AliHaider0781)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-ali--haider--eng-0A66C2?style=for-the-badge&logo=linkedin)](https://www.linkedin.com/in/ali-haider-eng)

**Open to full-time, remote, and freelance opportunities.**

⭐ If this project was useful or interesting, a star on the repo is appreciated.

</div>
