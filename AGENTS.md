# AGENTS.md

## Project overview

Chord Finder is a guitar chord voicing tool for **electric guitar in a band context**.
See [VISION.md](VISION.md) for the full product philosophy and musical intent.

Flask backend + Angular frontend. It finds voicings, does smart voice leading for progressions, and has a song editor/library with JWT auth.

## Architecture

```
Browser → Nginx (:3000) → /api/* → Flask (:5000) → PostgreSQL
                          else   → Angular SPA
```

- Backend: Flask + SQLAlchemy + dependency-injector
- Frontend: Angular 21 **zoneless** (no Zone.js), standalone components, signals
- Auth: JWT token in `Authorization: Bearer` header
- DI: `infrastructure/dependency/container.py`; Angular uses `inject()` in constructors

## Important files

| File | Purpose |
|------|---------|
| `src/api/chords.py` | Chord lookup, theory, qualities |
| `src/api/voice_leading.py` | Voice leading endpoint |
| `src/api/songs.py` | Song CRUD |
| `src/api/auth.py` | Login/register |
| `src/api/keys.py` | Diatonic key info |
| `src/infrastructure/authentication/jwt_service.py` | JWT encode/decode |
| `src/infrastructure/dependency/container.py` | DI wiring |
| `src/domain/voice_leading/service.py` | Voice leading algorithm |
| `src/domain/fretboard/calculator.py` | Fingering calc + validity |
| `src/domain/voicings/namer.py` | Voicing naming pipeline |
| `src/cli/seed_db.py` | DB seeding |
| `frontend/src/app/app.config.ts` | Angular providers (zoneless) |
| `frontend/src/app/services/api.service.ts` | HTTP client to backend |
| `frontend/src/app/services/auth.interceptor.ts` | Attaches JWT to requests |
| `frontend/angular.json` | Build config (source maps dev-only) |

## Conventions

- **Angular is zoneless** — do NOT add `provideZoneChangeDetection`, `NgZone`, or `zone.js`
- **Standalone components only** — no NgModules
- **Signals over RxJS** where possible (state = `signal`, streams = `Observable`)
- **Always use separate files** — never inline templates or styles. Every component has `.ts`, `.html`, `.scss`
- **Lazy routes** — each page is `loadComponent` in `app.routes.ts`
- **`inject()` in constructors/property initializers** — never at module level
- **SCSS** for component styles
- **No external UI lib** — custom CSS with CSS custom properties for theming

## Development

```bash
# Full stack with Docker
docker compose up --build

# Backend only (hot reload)
uv sync
uv run flask --app src run --debug --port 5000

# Frontend only (HMR, source maps, port 4200)
cd frontend && npm start

# Tests
cd frontend && npm test
uv run pytest
```

## Build & deploy

```bash
cd frontend && npm run build -- --configuration production
docker compose up --build -d
```
