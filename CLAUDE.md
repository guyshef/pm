# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Project Management MVP app: NextJS frontend + Python FastAPI backend, packaged in Docker. Features a Kanban board with drag-and-drop, and an AI chat sidebar (OpenRouter API) that can create/edit/move cards. Auth is hardcoded (user/password). SQLite for persistence.

Read `docs/PLAN.md` before starting work — it tracks what's complete and what's next.

## Architecture

- `frontend/` — Next.js 16 app (currently a frontend-only Kanban demo)
- `backend/` — FastAPI app (`backend/app/main.py`); will serve the built Next.js static files at `/`
- `backend/docker-compose.yml` — runs the backend container on port 8000
- `scripts/` — `start.sh` / `stop.sh` (and `.bat` equivalents) that run `docker-compose up/down` from `backend/`

The FastAPI backend will eventually serve the Next.js static export at `/`, so `next build` output goes into `backend/static/`.

### Frontend data model (`frontend/src/lib/kanban.ts`)

`BoardData` has `columns: Column[]` and `cards: Record<string, Card>`. Columns hold ordered `cardIds`. The `moveCard` utility handles all drag-and-drop reordering logic. State currently lives in React component state; will migrate to backend API.

## Commands

### Frontend (run from `frontend/`)

```bash
npm run dev          # dev server at http://127.0.0.1:3000
npm run build        # production static build
npm run lint         # ESLint
npm run test         # vitest unit tests (run once)
npm run test:unit:watch  # vitest in watch mode
npm run test:e2e     # Playwright e2e (auto-starts dev server)
npm run test:all     # unit + e2e
```

Run a single vitest test file:
```bash
npx vitest run src/lib/kanban.test.ts
```

Run a single Playwright test:
```bash
npx playwright test tests/kanban.spec.ts
```

### Backend (run from `backend/`)

```bash
docker-compose up --build    # build and start
docker-compose down          # stop
uvicorn app.main:app --reload  # local dev without Docker (uv required)
```

### Start/Stop scripts (from repo root)

```bash
./scripts/start.sh   # builds and starts Docker on port 8000
./scripts/stop.sh
```

## Coding Standards

- No over-engineering, no unnecessary defensive programming, no extra features
- No emojis anywhere
- When hitting issues: identify root cause with evidence before fixing
- Use latest idiomatic library versions
- Keep README minimal

## Color Scheme

- Accent Yellow: `#ecad0a`
- Blue Primary: `#209dd7`
- Purple Secondary: `#753991`
- Dark Navy: `#032147`
- Gray Text: `#888888`

## Environment

- `OPENROUTER_API_KEY` must be in `.env` at the project root
- AI model: `meta-llama/llama-3.2-3b-instruct` via OpenRouter
