# Sahaj Vyapar Requirements

Sahaj Vyapar is a voice-first, mobile-first business advisor for first-time rural entrepreneurs in India. It accepts location, margin capital, and business category, then returns a clear market view, deterministic feasibility and finance calculations, pricing and break-even guidance, SWOT, a downloadable report, and local-language voice support.

## Required product behavior

- Support English, Hindi, and Kannada UI labels with a persisted language toggle.
- Classify scheme financing from 10% margin money and 90% agency financing.
- Keep all money figures deterministic and label them as Calculated or Estimate.
- Support guest analysis and finance; saved reports/history are login-gated.
- Provide routes for landing, auth, analyse, results, finance planner, report, compare, reports, about, and a not-found state.
- Provide graceful limited-data fallbacks when external market, voice, or LLM services are unavailable.
- Keep the frontend and backend EMI implementations in sync through shared fixtures and tests.

## Scope boundaries

The current build uses deterministic mock market data in preview mode so the end-to-end experience is usable without external credentials. The FastAPI backend exposes the production-shaped contracts and deterministic finance pipeline. Supabase, Bhashini, Nominatim, Overpass, and an external LLM are integration seams, not silently invented live services.

## Explicit assumptions/placeholders

- Default interest rate, tenure, and moratorium are illustrative placeholders and must be confirmed with the lending agency.
- Seed pricing, revenue, and margin figures are estimates for demo purposes.
- Kannada UI is implemented as the recommended extension even though the original deck only required Kannada for voice.
- Registration is represented by a local demo session in preview; production Supabase Auth wiring remains an integration step.
- Census data is optional and absent by default, so market data is marked Limited.
- The managed Webdev database is enabled for the project; this preview keeps analysis/report state local so it remains deterministic and safe to demo.
