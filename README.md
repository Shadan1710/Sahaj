# Sahaj Vyapar – Business Advisor

Sahaj Vyapar is a voice-first, mobile-first planning tool for first-time rural entrepreneurs in India. It turns a location, margin capital, and business category into a practical market view, feasibility score, SWOT, pricing/break-even estimate, finance plan, report preview, and local-language listening experience.

## Run locally

Use Node 20+ and Python 3.11+. From the repository root:

```bash
pnpm install
pnpm dev
```

The frontend opens on port 3000 and defaults to deterministic mock mode so the whole journey works without external credentials. To run the API separately:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn app.main:app --app-dir backend --reload --port 8000
```

Switch the frontend to the API with `VITE_USE_MOCKS=false` and `VITE_API_URL=http://localhost:8000`. Docker Compose is also included for a backend on port 8000 and Vite on port 3000.

## API overview

`GET /api/health`, `GET /api/config/scheme`, `GET /api/categories`, `POST /api/finance/classify`, `POST /api/finance/calculate`, `POST /api/analyses`, `GET /api/analyses/{id}`, `POST /api/compare`, `POST /api/analyses/{id}/report`, `GET /api/reports`, `GET /api/reports/{id}/download`, and `POST /api/voice/intent` are implemented. FastAPI OpenAPI docs are available at `/docs` when the API is running.

## Configuration and Supabase notes

`frontend/.env.example` lists `VITE_API_URL`, Supabase URL/anon key, and mock mode. `backend/.env.example` lists the requested Supabase session pooler `DATABASE_URL`, JWT secret, LLM, Bhashini, CORS, and storage settings. In production, add SQLAlchemy models, Alembic migrations, Supabase Auth token verification, and RLS on all tables. The managed Webdev database is enabled for this project, but the preview intentionally uses local deterministic state to avoid mutating shared data during demonstration.

Suggested RLS baseline after migrations:

```sql
alter table categories enable row level security;
alter table analyses enable row level security;
alter table analysis_results enable row level security;
alter table comparisons enable row level security;
alter table reports enable row level security;
alter table profiles enable row level security;
-- No public policies. The backend connects through a trusted server role.
```

## Assumptions and placeholders

The 10% margin / 90% agency split and loan bands are scheme rules in code. Default interest rate 11.5%, 60-month tenure, 3-month interest-capitalised moratorium, scoring weights, seed pricing, and benchmark margins are illustrative placeholders or estimates and are labelled in the UI. Kannada UI is included as a recommended extension. Registration is a local demo session in preview; production should connect the screen to Supabase Auth. Census data is optional and the current build marks market data Limited. The report preview is browser-downloadable in mock mode; a production ReportLab pipeline should replace the preview file with a bundled Noto-font A4 PDF.

## Feature status

| Area | Preview status |
|---|---|
| Wizard, routing, responsive design, i18n | Fully usable in mock mode |
| Loan classifier, EMI, moratorium, schedule, affordability | Deterministic frontend and FastAPI implementations |
| Market map, competitors, feasibility, pricing, SWOT | Seeded limited-data demo with production-shaped seams |
| Compare, saved reports, report preview, listening | Fully usable in mock mode; local persistence |
| Supabase Auth, PostgreSQL/Alembic models, Bhashini, live OSM, external LLM | Integration seams and placeholders; credentials required |

## Tests

`pnpm test` runs frontend finance fixtures, `pnpm typecheck` checks TypeScript, and `pnpm backend:test` runs the Python finance tests.
