# Sahaj Vyapar Architecture & Design

## Architecture

The repository is a monorepo with `frontend/` for the Vite React 18 client and `backend/` for the Python 3.11 FastAPI API. The frontend defaults to mock handlers for fast preview and can switch to the API using `VITE_USE_MOCKS=false` and `VITE_API_URL`. The backend keeps business rules in pure service modules: scheme classification, EMI schedule generation, feasibility, pricing, break-even, and localized intent matching.

Money logic uses Decimal in Python and explicit rounding in TypeScript. External data providers are treated as replaceable seams. The demo implementation uses seeded categories and limited-data market records while preserving the API shapes needed for Supabase, Nominatim, Overpass, Bhashini, and an LLM client.

## Design options considered

- Field notebook utility (< 0.06): earthy, editorial, and calm for low-literacy users.
- Government portal modernized (< 0.08): structured and official but less approachable.
- Tech-forward fintech (< 0.05): efficient but too abstract for the audience.

**Chosen direction: Field notebook utility.**

### Design Movement
A contemporary field notebook: practical forms, ink-like type, warm paper surfaces, and trustworthy institutional green softened by saffron highlights.

### Core Principles
1. Familiar before clever: every action pairs an icon with plain words.
2. One decision at a time: wizard steps reduce cognitive load.
3. Numbers explain themselves: every financial figure carries Calculated or Estimate context.
4. Trust is visible: source badges, disclaimers, fallback states, and next steps are always close to the data.

### Color Philosophy
Deep forest green signals grounded progress and institutional trust. Saffron is reserved for action and attention, echoing India without turning the interface into a flag. Warm paper backgrounds reduce glare on low-end phones; ink charcoal preserves contrast for long-form guidance.

### Layout Paradigm
Use a left-aligned reading rail rather than a centered dashboard grid. On mobile, the interface becomes a stacked notebook: a sticky top bar, full-width cards, and a bottom action rail. Desktop adds a quiet side context rail and breathing room, not dense panels.

### Signature Elements
- A “margin → agency → plan” ribbon that makes scheme mechanics tangible.
- Ring gauges and rule bars that look like annotated field notes.
- Soft paper cards with a green edge marker for trusted or completed information.

### Interaction Philosophy
Large touch targets, visible focus, one primary CTA per view, and honest empty/error states. Voice is always available but never required. Motion is limited to progress, count-up, and gentle reveal; `prefers-reduced-motion` disables decorative movement.

### Animation
Use 180–260ms ease-out transitions, subtle card lift on hover, a slow ring count-up for scores, and skeleton shimmer only where waiting is unavoidable. Never make a critical number depend on animation.

### Typography System
Use Noto Sans for English, Noto Sans Devanagari for Hindi, and Noto Sans Kannada for Kannada. Base size is 17px with 1.6 line-height. Headings are bold and compact; labels are medium-weight with sentence case. Money figures use tabular numerals where available.

### Brand Essence
A pocket business advisor for rural India that turns a small margin into a clearer next step. Personality: grounded, encouraging, transparent.

### Brand Voice
Headlines: direct and human. CTAs: active and low-risk. Example lines: “Start with what you know.” “See the numbers before you borrow.”

### Wordmark & Logo
A simple sprout emerging from a ledger line: two leaf strokes above a short ruled line, with the wordmark set beside it. The favicon asset is a compact green sprout/ledger mark.

### Signature Brand Color
Sahaj Green `#14532D` — ownable, legible, and calm on paper.
