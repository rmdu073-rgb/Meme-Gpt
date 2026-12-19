<div align="center">

<img src="apps/web/public/og-image.jpg" alt="MemeGPT — AI Multimodal Semantic Meme & Reaction Engine" width="100%" />

# MemeGPT

**Turn plain-English situations into the exact reaction meme or GIF in milliseconds.**

[![CI](https://github.com/rmdu073-rgb/Meme-Gpt/actions/workflows/ci.yml/badge.svg)](https://github.com/rmdu073-rgb/Meme-Gpt/actions/workflows/ci.yml)
[![CI/CD Pipeline](https://github.com/rmdu073-rgb/Meme-Gpt/actions/workflows/deploy.yml/badge.svg)](https://github.com/rmdu073-rgb/Meme-Gpt/actions/workflows/deploy.yml)
[![Security Scan](https://github.com/rmdu073-rgb/Meme-Gpt/actions/workflows/security.yml/badge.svg)](https://github.com/rmdu073-rgb/Meme-Gpt/actions/workflows/security.yml)
[![FastAPI](https://img.shields.io/badge/FastAPI-2.0.0-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![ONNX Runtime](https://img.shields.io/badge/MiniLM%20ONNX-22.0%20MB%20int8-5C4EE5?logo=onnx&logoColor=white)](https://onnxruntime.ai/)
[![React + Vite](https://img.shields.io/badge/React%2019-Vite%206%20%2B%20Three.js-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Next.js](https://img.shields.io/badge/Next.js-14%20App%20Router-000000?logo=nextdotjs&logoColor=white)](https://nextjs.org/)
[![Vercel Ready](https://img.shields.io/badge/Vercel-Unified%20Serverless-000000?logo=vercel&logoColor=white)](https://vercel.com/new/clone?repository-url=https://github.com/rmdu073-rgb/Meme-Gpt)

[Watch Product Demo Video (LinkedIn)](https://www.linkedin.com/posts/meet-rabadiya-073-rmdu_metaai-metaglobalaihackathon-artificialintelligence-ugcPost-7523954334313922560-b4JE/) · [Founder Launch Post](https://lnkd.in/p/dbr4g4Ek) · [Deploy to Vercel](#production-deployment-vercel) · [API Reference](#api-reference)

</div>

---

## Executive Overview

Conventional meme and GIF pickers operate on brittle filename or keyword matching: searching `"production broke right before my weekend"` fails unless a template literally contains the word `"production"`.

**MemeGPT** is a production-grade, open-source **emotion-first multimodal semantic retrieval engine**. Describe a real-world situation in conversational language, and MemeGPT decodes the underlying sentiment, sarcasm, social context, and tone—returning ranked memes and animated GIFs via neural embeddings, composite behavioral re-ranking, multi-turn conversational refinement, and one-click clipboard/format delivery.

Built for speed, deployable in a **single unified serverless Vercel deployment** without PyTorch bloat, and engineered with modular storage, vector indexing, moderation, telemetry, and multi-client surfaces (Web App, Editorial Portal, Mobile Client, and Developer REST API).

---

## Live Product Demo & Meta Global AI Hackathon Showcase

> [!IMPORTANT]
> **Watch MemeGPT in Action:** The full-length product walkthrough and launch video showcased for the **Meta Global AI Hackathon** is published on LinkedIn:
>
> - **Full Video Demo & Architecture Walkthrough:** [Watch on LinkedIn (Meta Global AI Hackathon Showcase)](https://www.linkedin.com/posts/meet-rabadiya-073-rmdu_metaai-metaglobalaihackathon-artificialintelligence-ugcPost-7523954334313922560-b4JE/)
> - **Quick Founder Feature Post:** [Read & Watch via Shortlink (`lnkd.in/p/dbr4g4Ek`)](https://lnkd.in/p/dbr4g4Ek)

| Highlight in the Demo | What It Demonstrates |
| :--- | :--- |
| **Situation-to-Meme Search** | Typing nuanced scenarios (debugging nightmares, awkward meetings, deployment wins) and retrieving semantically aligned reaction templates ranked by emotional fit. |
| **Multi-Turn AI Chat Refinement** | Conversational follow-ups such as *"more sarcastic"*, *"keep it SFW for Slack"*, or *"make it about coding"* that preserve thread intent across turns. |
| **Animated GIF vs. Static PNG Delivery** | Instant format switching, real clipboard copy (PNG image / GIF URL / HTML embed), and direct media downloads across devices. |
| **Spatial 3D Glassmorphic UI** | Ambient WebGL/Three.js particle scene (`Canvas3DBackground`), tactile micro-interactions, trending leaderboards, saved collections, and telemetry dashboard. |

---

## What You Can Do With MemeGPT

### For Everyday Creators, Teams & Communities
- **Search by Situation, Not Keywords:** Express feelings, workplace irony, coding pain, relationship moments, exams, or celebrations in natural English—zero exact tag guessing required.
- **Refine Results Conversationally:** Use the **AI Chat Workspace** to steer results with one-tap tone modifiers (`more relatable`, `darker humor`, `work safe`, `dramatic`, `coding context`, `GIF only`).
- **One-Click Share & Copy Across Channels:** Copy image pixels directly into Slack/Discord/Notion/iMessage or grab shareable links and OpenGraph preview cards (`/meme/{slug}/og`).
- **Explore Live Trending & Browse Feeds:** Filter real-time community velocity rankings (`today`, `week`, `month`, `all`) across **13 curated categories** (`funny`, `tech`, `coding`, `office`, `work`, `wholesome`, `sports`, `tv`, `success`, `failure`, and more) and **64 emotion signals**.
- **Curate Custom Collections:** Save favorites into named personal collections with offline-resilient persistence.

### For Product & Engineering Teams
- **Run Neural Semantic Search in 22.92 MB:** Ships an `int8`-quantized `all-MiniLM-L6-v2` ONNX Runtime model (`22.04 MB`), fast HuggingFace `tokenizers` (`0.68 MB`), and precomputed 384-dim corpus vectors (`0.20 MB` `corpus_vectors.npz`)—delivering genuine neural cosine similarity inside strict serverless memory & bundle budgets **with zero PyTorch/CUDA runtime requirement**.
- **Upgrade Seamlessly to GPU / Container Infrastructure:** Swap into full `sentence-transformers` + `j-hartmann/emotion-english-distilroberta-base` + **Qdrant** vector ANN + **PostgreSQL** + **Upstash/Redis** + **Groq (`llama-3.1-8b-instant`)** query expansion + **Giphy** live fallback using environment configuration alone—no application code rewrite needed.
- **Integrate via Versioned REST API & Webhooks:** Full OpenAPI 3 documentation at `/docs`, `/redoc`, and `/openapi.json`, scoped API keys (`POST /api/v1/auth/api-keys`), rate limits, feedback instrumentation, and outbound developer webhook subscriptions.
- **Operate Safely with Moderation & Audit Trails:** Community safety flagging, admin review queues, audit logs, input sanitization checks, JWT + OAuth 2.0 auth flows, and automated database/trending maintenance jobs.

---

## System Architecture

```mermaid
flowchart TB
    User["Browser / Mobile / API Consumer"] --> Edge["Vercel Edge Routing (vercel.json)"]

    subgraph Frontend["Interactive Client Layer"]
        ViteSPA["Vite + React 19 + Three.js SPA<br/>(frontend/dist served at /)"]
        Landing["Interactive Product Tour<br/>(/landing -> landing.html)"]
        Portal["Next.js 14 Marketing & SEO Portal<br/>(apps/web)"]
        Mobile["Expo React Native App<br/>(apps/mobile)"]
    end

    Edge -->|"/, /landing"| ViteSPA
    Edge -->|"/api/*, /health, /docs, /sitemap.xml"| API["FastAPI Serverless Entry<br/>(api/index.py -> backend/app/main.py)"]

    subgraph Pipeline["AI Semantic Search & Reranking Engine"]
        Sanitize["Prompt Guard & LRU / Redis Cache"]
        Embed["384-dim Neural Encoder<br/>(ONNX int8 MiniLM | SentenceTransformer)"]
        Emotion["Emotion Classifier<br/>(DistilRoBERTa | Lexicon Signal)"]
        LLM["Optional Groq Llama 3.1<br/>Contextual Query Expansion"]
        Search["Hybrid Retrieval<br/>(Qdrant ANN | In-Memory Vectors | FTS)"]
        Rerank["Composite Reranker<br/>(Semantic + Emotion + Popularity + Freshness)"]
        Media["Live Media Enrichment<br/>(Catalog 145+ Seeded | Giphy | R2 CDN)"]
    end

    API --> Sanitize --> Embed --> Search
    Sanitize --> Emotion --> Rerank
    Sanitize --> LLM --> Search
    Search --> Rerank --> Media

    subgraph Persistence["Data & State Backends"]
        SQL["PostgreSQL / Neon or SQLite<br/>(/tmp/memegpt.db on Vercel cold start)"]
        Vec["Qdrant Cloud / Local / NPZ Corpus"]
        Cache["Upstash Redis / In-Memory TTL Cache"]
    end

    API --> SQL
    Search --> Vec
    Sanitize --> Cache
```

### AI Retrieval & Multi-Stage Reranking Pipeline

```mermaid
sequenceDiagram
    participant U as User Query
    participant L as LLM Expander (Groq)
    participant E as Encoder (MiniLM ONNX / Torch)
    participant C as Emotion Classifier
    participant S as Vector / Hybrid Retriever
    participant R as Composite Reranker

    U->>E: "When deployment succeeds on Friday at 4:59 PM"
    par Contextual Enrichment
        U->>L: Rewrite situation -> emotional tropes & metaphors
        U->>C: Detect top emotions (relief, fear, humor, irony)
    end
    L-->>E: Expanded semantic queries
    E->>S: Cosine similarity over 384-dim L2 vectors
    S-->>R: Candidate pool + similarity scores
    C-->>R: Emotion probability distribution
    R-->>U: Top ranked memes (confidence, explanation, GIF/PNG URLs)
```

---

## Tech Stack & Component Matrix

| Layer | Technology | Role in MemeGPT | Location |
| :--- | :--- | :--- | :--- |
| **API Runtime** | **FastAPI**, Uvicorn, Pydantic v2, SQLAlchemy | Async REST API v2.0, validation, OpenAPI docs, SPA/serverless adapter | `backend/app/`, `api/index.py` |
| **Neural Embeddings** | **ONNX Runtime (`int8`)**, `tokenizers`, NumPy / `all-MiniLM-L6-v2` | Sub-50ms 384-dim semantic sentence embeddings (`22.92 MB` serverless footprint) | `backend/app/services/onnx_encoder.py`, `backend/models/minilm-onnx/` |
| **Emotion & Vision ML** | `j-hartmann/emotion-english-distilroberta-base`, OpenCLIP | Deep 7-emotion classification & image caption/tag enrichment (local/container tier) | `backend/app/services/embedding_service.py` |
| **LLM Intelligence** | **Groq API (`llama-3.1-8b-instant`)** | Sub-second query expansion, metaphor generation, and conversational refinement | `backend/app/services/llm_service.py` |
| **Vector & Relational Data** | **Qdrant**, PostgreSQL (Neon), SQLite (`memegpt.db`) | ANN vector retrieval, persistent meme/user telemetry, cold-start auto-seeding | `backend/app/database.py`, `backend/data/memes.json` |
| **Caching & Rate Limits** | **Upstash Redis** + In-memory LRU fallback | Sub-millisecond query result caching & distributed API key throttling | `backend/app/services/cache_service.py` |
| **Primary Web App** | **React 19, TypeScript, Vite 6, Three.js** | Search, Chat Refinement, Trending, Browse, Saved Collections, Stats, Admin console | `frontend/` |
| **Editorial & SEO Web** | **Next.js 14 App Router**, Prisma Schema, Tailwind | Static & ISR content hub, dynamic `/meme/[slug]` pages, blog & sitemap generation | `apps/web/`, `prisma/` |
| **Mobile Companion** | **Expo / React Native** | Cross-platform iOS/Android client wired to MemeGPT REST & push endpoints | `apps/mobile/` |
| **CI/CD & Hosting** | **GitHub Actions**, **Vercel**, Railway/Docker | Automated pytest/Vitest/Next builds, Bandit/npm-audit scans, daily cron maintenance | `.github/workflows/`, `vercel.json` |

---

## Graceful Degradation Matrix

MemeGPT runs cleanly from zero-config local/serverless mode all the way to full multi-service production:

| Optional Dependency | Configured (Production Tier) | Unconfigured (Zero-Secret / Cold Start) |
| :--- | :--- | :--- |
| **`SECRET_KEY`** | Full JWT signing, refresh rotation, session auth | Enforced fail-closed in `APP_ENV=production`; auto-managed ephemerally in dev/test |
| **Database (`DATABASE_URL`)** | PostgreSQL / Neon managed persistence | Local `backend/memegpt.db` or Vercel ephemeral `/tmp/memegpt.db` auto-seeded with **145 curated memes** |
| **Vector Engine (`QDRANT_URL`)** | Distributed Qdrant ANN vector search | Precomputed ONNX `corpus_vectors.npz` cosine semantic search + lexical fallback |
| **Embeddings Runtime** | `sentence-transformers` (PyTorch) or ONNX | **ONNX Runtime int8 MiniLM** on Vercel/serverless; graceful keyword fallback if assets missing |
| **Groq (`GROQ_API_KEY`)** | LLM situation expansion & empathetic chat replies | Deterministic intent parser + rule-based conversational refinement |
| **Giphy (`GIPHY_API_KEY`)** | Real-time animated GIF enrichment blended into results | Verified Imgflip/seeded catalog URLs with zero fabricated/broken CDN placeholders |
| **Redis (`UPSTASH_REDIS_*`)** | Distributed Redis cache & rate limits | Process-local TTL/LRU cache and sliding-window limiter |

---

## Monorepo Architecture

```text
Meme-Gpt/
├── api/
│   └── index.py                     # Unified Vercel Python serverless entry (exports FastAPI app)
├── backend/
│   ├── app/
│   │   ├── api/v1/                  # Modular versioned routers (search, memes, trending, chat, auth, admin, ...)
│   │   ├── core/                    # JWT auth helpers, background jobs, attestation/security primitives
│   │   ├── services/                # ONNX encoder, semantic search, reranker, LLM, Giphy, moderation, trending
│   │   ├── config.py                # Pydantic settings & Vercel/container environment detection
│   │   ├── database.py              # ORM models, SQLite/PostgreSQL engine, auto-seeding
│   │   └── main.py                  # FastAPI lifespan, middleware, security headers, legacy compatibility
│   ├── data/
│   │   ├── memes.json               # 145 curated reaction templates (categories, emotions, verified URLs)
│   │   └── embeddings.json          # Serialized corpus metadata
│   ├── models/minilm-onnx/          # Serverless int8 ONNX MiniLM bundle (22.92 MB total)
│   ├── scripts/                     # ONNX export, corpus vector builder, dataset collectors, Qdrant indexers
│   ├── tests/                       # 156 pytest modules covering API, AI pipeline, security, SEO & deployment
│   └── requirements.txt             # Full local/container ML & development dependencies
├── frontend/                        # Vite + React 19 + Three.js production web UI (output: frontend/dist)
├── apps/
│   ├── web/                         # Next.js 14 editorial landing pages, blog & dynamic meme SSR/ISR site
│   └── mobile/                      # Expo React Native mobile client
├── scripts/                         # Cron maintenance, evaluation benchmarks, blog generator, backup manager
├── docs/                            # Engineering specifications, domain architecture & security runbooks
├── .github/workflows/               # ci.yml, deploy.yml, security.yml, cron.yml, trending.yml, health_check.yml
├── requirements.txt                 # Lean Vercel serverless Python dependency manifest (torch-free)
└── vercel.json                      # Unified root Vercel routing & build config (Vite SPA + FastAPI)
```

---

## API Reference

FastAPI mounts all v1 routes under both `/api/v1/*` and `/api/*`, plus root convenience aliases. Interactive OpenAPI documentation is available at `/docs` and `/redoc`.

### Core Endpoints

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `POST` | `/api/v1/search` | Hybrid semantic situation search (`query`, `format_preference`, `category`, `limit`, `page`) |
| `POST` | `/api/analyze` | Direct compatibility alias for situation search & emotion breakdown |
| `POST` | `/api/v1/chat/refine` | Multi-turn conversational refinement maintaining per-session filter & tone history |
| `GET` | `/api/v1/trending` | Velocity-scored trending feed (`period=today\|week\|month\|all`, `category`, pagination) |
| `GET` | `/api/v1/memes` | Browse, filter, and search the meme catalog with multi-format links |
| `GET` | `/api/v1/memes/{id_or_slug}` | Detailed meme record + related recommendations + format variants |
| `POST` | `/api/v1/feedback` | Record click, copy, download, share, or upvote/downvote engagement signals |
| `GET` / `POST` | `/api/v1/favorites`, `/api/v1/collections` | Session & account bookmarks organized into named collections |
| `GET` | `/api/v1/categories`, `/api/stats` | Category inventory + live telemetry (`totalMemes`, `totalSearches`, `embeddingBackend`, `version`) |
| `POST` | `/api/v1/auth/register`, `/login`, `/api-keys` | Account auth (JWT + OAuth stubs) and developer API key management |
| `GET` / `POST` | `/api/v1/moderation/queue`, `/flag`, `/review` | Community reporting & admin moderation workflow |
| `GET` | `/health`, `/api/v1/health` | Dependency diagnostics (DB latency, Redis, Qdrant, active embedding engine, retrieval mode) |

### Example Request

```bash
curl -X POST http://localhost:8000/api/v1/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "When my code passes every test on Friday at 4:59 PM",
    "format_preference": "any",
    "limit": 5
  }'
```

---

## Developer Workflow & Verification

### Running the Full Verification Suite

| Component | Command | Coverage |
| :--- | :--- | :--- |
| **Backend (FastAPI + AI Pipeline)** | `cd backend && APP_ENV=test SECRET_KEY=dev_test_secret_key_for_ci_at_least_32b pytest tests/ -m "not timing" --cov=app --cov-fail-under=80` | 156 test modules covering search relevance, ONNX fallback, auth/security headers, Vercel cold start, DB migrations, and API contracts |
| **Latency Benchmarks** | `cd backend && APP_ENV=test SECRET_KEY=dev_test_secret_key_for_ci_at_least_32b pytest tests/test_performance.py -m timing -v` | Validates embedding, vector lookup, and end-to-end SLA latency ceilings |
| **Frontend (React + Vite)** | `cd frontend && npm test && npx tsc --noEmit && npm run build` | 38 Vitest tests across 7 suites, strict TypeScript check, and Vite production bundle |
| **Marketing / SEO Portal** | `python scripts/generate_blog_posts.py && cd apps/web && npx tsc --noEmit && npm run build` | Validates blog manifest sync, TypeScript, and static generation across 21 Next.js routes |
| **Static Lint & Security** | `cd backend && ruff check . --select E9,F63,F7,F82 && python scripts/verify_env.py` | Syntax/undefined-name checks + fail-closed environment audit |

---

## Local Development

### Prerequisites
- Python **3.11+** (`3.11` / `3.12`)
- Node.js **22+**

### Start Full Stack Locally

1. **Install dependencies:**
   ```bash
   pip install -r backend/requirements.txt
   npm --prefix frontend ci
   ```
2. **Configure optional environment variables** (works out of the box in `development` mode with zero external keys; copy `.env.example` or add `GROQ_API_KEY` / `GIPHY_API_KEY` for live LLM + GIF enrichment):
   ```bash
   cp .env.example .env
   ```
3. **Run backend and frontend:**
   ```bash
   # Terminal 1 — FastAPI API & ONNX/Torch semantic engine (http://localhost:8000/docs)
   cd backend
   python -m uvicorn app.main:app --reload --port 8000

   # Terminal 2 — React 19 + Vite UI (http://localhost:5173)
   cd frontend
   npm run dev
   ```

---

## Production Deployment (Vercel)

When importing this repository into Vercel, Vercel detects 4 directories (`apps/web`, `backend`, `frontend`, and root **`app`**).

> [!TIP]
> **Import the root `app` (`/`) project—not `backend/` directly.**
> - Root **`vercel.json`** + **`requirements.txt`** + **`api/index.py`** deploys **both** the React/Vite SPA (`frontend/dist`) and the FastAPI semantic backend on a **single same-origin Vercel deployment** using the **22.92 MB ONNX MiniLM bundle** (avoiding `backend/requirements.txt`'s `torch` package which exceeds Vercel's bundle limit).
> - Importing `frontend/` alone leaves `/api/*` without a backend unless pointed at an external Railway/Render URL.

### One-Click Unified Deploy

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/rmdu073-rgb/Meme-Gpt&env=APP_ENV,SECRET_KEY&envDescription=Set%20APP_ENV%3Dproduction%20and%20a%2064-hex%20SECRET_KEY&project-name=memegpt)

### Required & Recommended Vercel Environment Variables

| Variable | Required | Value / Notes |
| :--- | :--- | :--- |
| `APP_ENV` | **Yes** | `production` |
| `SECRET_KEY` | **Yes** | Cryptographically random secret (`>= 32` chars, e.g. `openssl rand -hex 32`) |
| `VITE_API_URL` | Leave unset / empty | Uses same-origin `/api/*` rewrites cleanly with zero CORS issues |
| `DATABASE_URL` | Optional | Managed PostgreSQL / Neon URL (without it, Vercel uses auto-seeded `/tmp/memegpt.db`) |
| `GROQ_API_KEY` | Optional | Enables Groq `llama-3.1-8b-instant` situation expansion & chat responses |
| `GIPHY_API_KEY` | Optional | Blends live animated reaction GIFs into search results |
| `QDRANT_URL` / `QDRANT_API_KEY` | Optional | Managed Qdrant cluster for high-scale vector ANN search |
| `UPSTASH_REDIS_REST_URL` / `_TOKEN` | Optional | Serverless Redis query caching & distributed rate limiting |

---

## Security, Governance & CI/CD

- **CI/CD Automation:** Every push runs [`ci.yml`](.github/workflows/ci.yml), [`deploy.yml`](.github/workflows/deploy.yml), and [`security.yml`](.github/workflows/security.yml) (pytest, Vitest, Next.js build, Ruff, Bandit static security scan, and `npm audit`).
- **Fail-Closed Production Auth:** `backend/app/config.py` blocks startup in `APP_ENV=production` if `SECRET_KEY` is missing or matches known insecure placeholders.
- **Hardened HTTP Surface:** Configured Content Security Policy headers, rate-limited endpoints, CORS host validation (including `*.vercel.app` preview deployments), and SQL/XSS/prompt-injection guardrails.
- **Contributing:** See [CONTRIBUTING.md](CONTRIBUTING.md) for branch conventions, Conventional Commits, and test expectations.

---

<div align="center">

Built by **[Meet Rabadiya](https://www.linkedin.com/posts/meet-rabadiya-073-rmdu_metaai-metaglobalaihackathon-artificialintelligence-ugcPost-7523954334313922560-b4JE/)** · Watch the Demo Video on [LinkedIn](https://lnkd.in/p/dbr4g4Ek)

</div>
