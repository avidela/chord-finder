# Chord Finder — Electric Guitar Arranger

Finds guitar chord voicings, builds voice-led progressions with section character arcs,
and manages songbooks. See [VISION.md](VISION.md) for the full product philosophy.

## Stack

| Layer    | Tech                            |
|----------|---------------------------------|
| Frontend | Angular 21 (zoneless, signals)  |
| Backend  | Python / Flask + PostgreSQL     |
| Infra    | Docker Compose                  |

## Quick start

```bash
docker compose up --build
```

- App: `http://localhost:3000`
- API: `http://localhost:5000`
- DB admin: `http://localhost:8080` (Adminer)
- Default login: `admin` / `chordfinder` (set via `DEFAULT_USER` / `DEFAULT_PASS` env vars)
- Quick start: `cp .env.example .env`, edit secrets, `docker compose up --build`

## Dev (local)

```bash
uv sync --group dev
uv run flask --app src run --debug --port 5000   # backend
cd frontend && npm start                          # frontend → http://localhost:4200
```

## Tests & tooling

```bash
uv run pytest                   # 64+ tests
uv run ruff check src/          # lint
uv run ruff format src/         # format
uv run deptry .                 # dependency check
uv run pre-commit run --all-files  # all hooks
```

Pre-commit hooks run automatically on commit (ruff lint + format) and push (deptry).

## Project layout

```
src/
  domain/              Business logic (chords, fretboard, voicings, voice leading)
  infrastructure/      Persistence, auth, DI container
  api/                 Controllers (chords, keys, songs, songbooks, auth, voice leading)
  cli/                 flask seed-db
  app.py               App factory

frontend/src/app/
  pages/               Lazy-loaded: public browse, song view, editor, library, login
  services/            API, auth, voice-leading, song editor state
  components/          Chord tile, tab renderer, add-chord panel

migrations/            Alembic DB migrations
```

## Key commands

```bash
docker exec chord_finder_backend flask seed-db     # re-seed voicings
docker compose up -d --build frontend               # rebuild frontend
docker compose up -d --build backend                # rebuild backend
```
