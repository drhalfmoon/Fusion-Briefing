# Fusion Pulse

Self-hosted, Dockerized morning briefing web application for **nuclear fusion theory and plasma physics**. Fusion Pulse automatically ingests recent papers from arXiv (`physics.plasm-ph`) and major fusion journals every morning at 8:00 AM, triages them through a two-stage Google Gemini structured-JSON pipeline, and presents a high-contrast academic briefing with PDF export and personal note-taking.

## Features

- **Multi-Source Ingestion (`/api/ingest` + 8:00 AM Cron):**
  - arXiv (`cat:physics.plasm-ph`)
  - *Nuclear Fusion* (IOP)
  - *Physics of Plasmas* (AIP)
  - *Journal of Plasma Physics* (Cambridge)
  - *Physical Review Letters* (Plasma Physics section)
  - 48-hour lookback window with automatic DOI / arXiv ID deduplication in SQLite.
- **Two-Stage Gemini Triage:**
  - **Stage 1:** Rapid relevance and breakthrough-potential editorial screen.
  - **Stage 2:** Strict JSON structured output (`significance_score` 1–10, `is_highlight`, `categories`, `headline`, `why_it_matters`, `technical_summary`, `codes_or_devices`).
- **Interactive Academic Reader Dashboard:**
  - **Header:** Past-date briefing selector, **Run Briefing Now** manual trigger with live status polling, **Seed Demo** button for instant offline end-to-end testing, and **Export PDF**.
  - **Section 1 — Significant Advancements:** Hero cards for score ≥ 8 highlights with expandable **Technical Deep Dive** drawers.
  - **Section 2 — Field Scan:** Compact, searchable list with category chips and journal filters.
  - **Section 3 — Saved Archive:** Star any paper and save persistent personal research notes.
- **Server-Side PDF Export:** Clean, print-ready academic PDF briefing at `GET /api/briefings/{date}/pdf`.

## Quick Start (Docker)

1. Copy the environment template and add your Gemini API key (optional — leave blank to test with Seed Demo / heuristic fallback):
   ```bash
   cp .env.example .env
   ```
2. Build and launch with Docker Compose:
   ```bash
   docker compose up --build -d
   ```
3. Open **http://localhost:8000** in your browser.
4. Click **Seed Demo** to populate a realistic fusion morning briefing immediately, or **Run Briefing Now** to ingest live papers from arXiv and journal RSS feeds.

## Local Development (Without Docker)

### Backend
```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --reload --port 8000
```

### Frontend (Node 18+ / 20+)
```bash
cd frontend
npm install
npm run dev
```
Open **http://localhost:5173** (API requests automatically proxy to `http://localhost:8000`).

## Deploy to Render (24/7 Cloud Hosting + HTTPS + Persistent SQLite)

Fusion Pulse includes a ready-to-deploy [render.yaml](render.yaml) Blueprint that provisions:
- Docker build & automatic HTTPS URL
- 1 GB persistent disk mounted at `/app/data` for SQLite (`fusion_pulse.db`)
- Always-on Starter instance so the daily 8:00 AM briefing cron runs reliably
- Built-in HTTP Basic Auth protecting the entire UI and API (while leaving `/api/health` open for Render health checks)

### Steps
1. Push this directory to a GitHub repository (private or public).
2. In the [Render Dashboard](https://dashboard.render.com/), click **New + → Blueprint** and connect your repository.
3. Render automatically reads `render.yaml` and prompts you for the two secret environment variables:
   - `GEMINI_API_KEY` — your Google Gemini API key
   - `APP_PASSWORD` — choose a strong password for the web login (username defaults to `admin`, configurable via `APP_USERNAME`)
4. Click **Apply**. Once deployed, visit your `https://<your-service>.onrender.com` URL and sign in with `APP_USERNAME` / `APP_PASSWORD`.

## Configuration (`.env`)

| Variable | Default | Description |
| --- | --- | --- |
| `GEMINI_API_KEY` | *(empty)* | Google Gemini API key for live two-stage triage |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model for Stage 2 structured synthesis |
| `GEMINI_FAST_MODEL` | `gemini-2.5-flash` | Gemini model for Stage 1 rapid screening |
| `APP_USERNAME` | `admin` | HTTP Basic Auth username |
| `APP_PASSWORD` | *(empty)* | HTTP Basic Auth password (leave blank to disable auth locally) |
| `DATABASE_URL` | `sqlite:///./data/fusion_pulse.db` | SQLite path (persisted to `/app/data` in Docker / Render) |
| `CRON_HOUR` / `CRON_MINUTE` | `8` / `0` | Daily scheduled ingestion time |
| `TIMEZONE` | `UTC` | IANA timezone for the daily cron schedule (set to `America/New_York` in `render.yaml`) |
| `LOOKBACK_HOURS` | `48` | Rolling publication window for ingestion |
| `MOCK_MODE` | `false` | Set `true` to default scheduled/manual runs to seed papers |
