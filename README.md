# Chord Finder — Electric Guitar Arranger

Finds guitar chord voicings and builds voice-led progressions.

## Stack

| Layer    | Tech                            |
|----------|---------------------------------|
| Frontend | Angular 21 (zoneless, signals)  |
| Backend  | Python / Flask + PostgreSQL     |
| Infra    | Docker Compose                  |

## Quick start

```bash
docker compose up --build               # production (minified)
BUILD_CONFIG=development docker compose up --build  # dev (source maps)
```

- App: `http://localhost:3000`
- API: `http://localhost:5000`
- DB admin: `http://localhost:8080` (Adminer)
- Login: `admin` / `chordfinder` (set via `DEFAULT_USER` / `DEFAULT_PASS` env vars)

## Dev (local)

```bash
# Backend
uv sync
uv run flask --app src run --debug --port 5000

# Frontend (with HMR, source maps)
cd frontend && npm start    # → http://localhost:4200
```

## Project layout

```
├── src/                    # Flask backend
│   ├── api/routes.py       # REST endpoints (/api/v1)
│   ├── auth/               # JWT auth
│   ├── implementations/    # Chord logic, voice leading
│   └── containers.py       # DI container
├── frontend/src/app/
│   ├── pages/              # Lazy-loaded routes
│   ├── services/           # Auth, API, theme, SW
│   └── components/         # Tab renderer
├── migrations/             # Alembic DB migrations
└── docker-compose.yml
```

## Key commands

```bash
cd frontend && npm run build -- --configuration production
cd frontend && npm test
cd frontend && npx prettier --write src/
uv run ruff check src/
uv run alembic upgrade head
```
