<div align="center">

# MemeGPT

### Say anything. Get the perfect meme.

**MemeGPT is an AI meme search engine.** Describe a moment in plain language, like *"the server is on fire but I'm calm"*, and it finds the meme that fits, in the format your platform wants.

[Features](#features) · [How it works](#how-it-works) · [Architecture](#architecture) · [Tech stack](#tech-stack) · [Deploy](#deploy-to-vercel) · [Develop](#local-development) · [Roadmap](#roadmap)

</div>

---

## Why MemeGPT

You know the perfect meme exists. Finding it is the problem.

- **Keyword search misses the point.** GIF search engines match words, not situations. "My code works but I don't know why" shares no keywords with the meme you actually want.
- **Every platform wants a different format.** WhatsApp wants GIFs, Instagram wants images, Discord wants WebP, Reels want MP4.
- **Hunting takes minutes.** People scroll through hundreds of saved images to find the one that fits.

MemeGPT understands *meaning*. It turns your sentence into a semantic vector with a transformer model, reads the emotion behind it, and ranks memes by how well they fit the situation, not by shared words.

## Features

| | Feature | What it does |
|---|---|---|
| 🧠 | **Situation search** | Free-text input up to 2,000 characters. Semantic retrieval with a MiniLM sentence transformer, re-ranked by emotion, keywords and popularity. |
| 💬 | **Conversational refinement** | Follow-ups like "more sarcastic", "like the second one but as a GIF" or "something wholesome" re-rank the session without retyping. |
| 🎭 | **Emotion detection** | A DistilRoBERTa classifier (or a rule fallback) detects joy, sadness, anger, fear, surprise and disgust, and boosts memes with the matching tone. |
| 🖼️ | **Every format** | One record per meme with image, GIF, MP4 and WebP references. Format is a *preference* that boosts matches, never a filter that hides good results. |
| 📋 | **Copy, download, share** | One-click clipboard copy, download, and shareable `/meme/<slug>` pages with Open Graph previews. |
| 🔥 | **Trending** | Rankings driven by real usage: downloads, copies, shares and votes, with time decay. |
| ⭐ | **Favorites & collections** | Save memes, build named collections and keep a history, with no account required (anonymous session IDs). |
| 👍 | **Feedback loop** | Votes and actions feed a popularity signal that improves ranking over time, plus per-session personalisation. |
| 🔐 | **Accounts & API keys** | Email/password and Google/GitHub OAuth, JWT access/refresh tokens, and tiered API keys for developers. |
| 🛡️ | **Moderation** | Users flag content; admins review a queue. Removed memes are excluded from every retrieval path. |
| 📈 | **SEO site** | A Next.js site that pre-renders a page for every meme, plus category hubs, a blog, `sitemap.xml` and JSON-LD. |
| 📱 | **Mobile app** | An Expo / React Native app with search, trending, library, offline cache and the native share sheet. |

## How it works

Every search runs through a six-stage pipeline.

```mermaid
flowchart LR
    Q["Your sentence"] --> C{"Cache<br/>hit?"}
    C -- yes --> R["Results in ~15 ms"]
    C -- no --> I["Intent<br/>Groq LLM or rules"]
    C -- no --> E["Emotion<br/>DistilRoBERTa"]
    I --> T["Query text<br/>situation + emotion + keywords"]
    E --> T
    T --> V["Embed<br/>MiniLM-L6-v2, 384-d"]
    V --> S["Retrieve<br/>cosine top-k"]
    S --> K["Re-rank<br/>semantic + lexical + emotion<br/>+ popularity + format"]
    K --> D["De-duplicate<br/>+ personalise"]
    D --> R
```

1. **Understand.** The query is sanitised, then intent (situation, tone, keywords, categories) and emotion are extracted in parallel. With an LLM key, Groq's `llama-3.1-8b-instant` returns structured JSON intent; without one, a multilingual rule parser takes over.
2. **Embed.** The enriched query is encoded by **`sentence-transformers/all-MiniLM-L6-v2`** into a normalised 384-dimensional vector. Every meme is embedded from its name, dialogue, explanation, keywords, categories and emotions.
3. **Retrieve.** Cosine similarity against the corpus: Qdrant approximate-nearest-neighbour search when configured, otherwise an exact in-process NumPy search (about 1 ms per thousand memes).
4. **Re-rank.** A composite score blends semantic similarity with keyword overlap, emotion affinity, popularity, recency and format preference. Name variants of the same meme are collapsed.
5. **Personalise.** Categories you have liked, copied or shared in this session get a gentle boost.
6. **Respond.** The response carries the top matches with confidence scores, the detected emotion and resolved media URLs, and is cached for an hour.

**The service never goes dark.** Every external dependency has a fallback. If the LLM is down, the rule parser takes over. If the vector database is unreachable, in-process semantic search is used. If Redis is absent, an in-memory cache is used. `GET /health` reports exactly which mode is live (`retrieval: vector | semantic | keyword`).

### Running a transformer on serverless

The full PyTorch stack is about 1 GB, far beyond a serverless function's limit. MemeGPT ships the same MiniLM encoder as an **int8 per-channel quantized ONNX graph** (23 MB, 0.992 cosine agreement with the original model), run by `onnxruntime`. Corpus vectors are **precomputed at build time** and keyed by a hash of each meme's text, so a cold start doesn't re-embed the catalogue, and any changed meme is re-embedded automatically. Locally and in containers the original PyTorch model is used.

## Architecture

```mermaid
flowchart TB
    subgraph Clients
        SPA["Web app<br/>React 19 + Vite"]
        WEB["SEO site<br/>Next.js 14"]
        MOB["Mobile<br/>Expo / React Native"]
    end

    subgraph Vercel
        STATIC["Static SPA<br/>(CDN)"]
        FN["Python function<br/>FastAPI on api/index.py"]
    end

    SPA --> STATIC
    SPA -- "/api/*" --> FN
    WEB -- "/api/v1/*" --> FN
    MOB -- "HTTPS" --> FN

    FN --> DB[("PostgreSQL<br/>(SQLite for dev)")]
    FN -. optional .-> QD[("Qdrant<br/>vector DB")]
    FN -. optional .-> RD[("Redis<br/>cache + rate limits")]
    FN -. optional .-> LLM["Groq LLM"]
    FN --> MEDIA["Meme media<br/>Imgflip / Giphy / R2 CDN"]
```

| Layer | Responsibility |
|---|---|
| **API** (`backend/app`) | FastAPI app with versioned routes under `/api/v1`, Pydantic validation, tiered rate limiting, structured JSON logging, security headers and a uniform error envelope. |
| **AI services** (`backend/app/services`) | Embedding (PyTorch or ONNX), emotion, LLM intent, search, re-ranking, chat refinement and recommendation orchestration. |
| **Data** | SQLAlchemy models for memes, users, API keys, votes, feedback, favorites, collections, flags and search logs. Raw queries are hashed and never stored. |
| **Web app** (`frontend/`) | Chat-style search, search, trending, favorites, stats and admin tabs, plus a PWA with light/dark themes. |
| **SEO site** (`apps/web/`) | Statically generated meme and category pages, a blog, sitemap and structured data. |
| **Mobile** (`apps/mobile/`) | Expo Router app with offline cache and push notifications. |

## Tech stack

| Area | Technology |
|---|---|
| **AI / ML** | Sentence-Transformers `all-MiniLM-L6-v2` · ONNX Runtime (int8 quantized) · Hugging Face Transformers · `j-hartmann/emotion-english-distilroberta-base` · Groq `llama-3.1-8b-instant` · CLIP / BLIP / Tesseract for the offline image pipeline |
| **Backend** | Python 3.12 · FastAPI · Pydantic v2 · SQLAlchemy 2 · Alembic · python-jose (JWT) · passlib/bcrypt · NumPy |
| **Search & data** | PostgreSQL / SQLite · Qdrant (named vectors) · Redis / Upstash |
| **Web** | React 19 · Vite 6 · TypeScript · Zustand · TanStack Query · React Hook Form · Framer Motion |
| **SEO site** | Next.js 14 (App Router) · Tailwind CSS |
| **Mobile** | Expo · React Native · Expo Router |
| **Platform** | Vercel (static + Python functions) · GitHub Actions · Sentry · Docker for local full-stack |

## API at a glance

Interactive documentation is served at `/docs` (Swagger) and `/redoc`.

```http
POST /api/v1/search
Content-Type: application/json

{ "query": "my code worked locally but fails in production", "limit": 5 }
```

```jsonc
{
  "success": true,
  "detected_emotion": "fear",
  "results": [
    { "name": "This Is Fine Dog in Fire", "confidence": 0.91,
      "image_url": "https://i.imgflip.com/...", "share_url": ".../meme/this-is-fine-dog-in-fire" }
  ],
  "response_time_ms": 84
}
```

| Endpoint | Purpose |
|---|---|
| `POST /api/v1/search` | Semantic meme search |
| `POST /api/v1/chat/refine` | Conversational refinement within a session |
| `GET /api/v1/memes`, `GET /api/v1/memes/{slug}` | Browse and look up memes |
| `GET /api/v1/trending` | Trending rankings |
| `POST /api/v1/feedback`, `POST /api/v1/vote` | Feedback signals |
| `GET/POST /api/v1/favorites`, `/api/v1/collections` | Library |
| `POST /api/v1/auth/*` | Register, login, OAuth, API keys |
| `POST /api/v1/moderation/flag` | Report content (admin review queue) |
| `GET /health` | Liveness, meme count, embedding backend and retrieval mode |

## Deploy to Vercel

The repository root deploys as **one Vercel project**: the React app is served statically, and the whole FastAPI backend runs as a Python function at `api/index.py`. Routing is defined in [`vercel.json`](vercel.json).

1. **Import** the GitHub repository in Vercel, with the root directory set to the repository root. The build and install commands come from `vercel.json`.
2. **Set environment variables.** See [`.env.vercel.example`](.env.vercel.example).

   | Variable | Required | Notes |
   |---|---|---|
   | `SECRET_KEY` | ✅ | `python -c "import secrets; print(secrets.token_hex(32))"`. The app refuses to boot in production with a weak key. |
   | `APP_ENV` | ✅ | `production` |
   | `DATABASE_URL` | Recommended | A PostgreSQL connection string. Without it, each instance uses a temporary SQLite copy seeded with the full catalogue: search, trending and browsing work, but favorites, votes, accounts and admin edits do not persist. |
   | `GROQ_API_KEY` | Optional | LLM intent parsing (rule-based fallback otherwise). |
   | `QDRANT_URL`, `QDRANT_API_KEY` | Optional | Managed vector search (in-process semantic search otherwise). |
   | `REDIS_URL` | Optional | Shared cache and rate limits across instances. |
   | `GIPHY_API_KEY`, `SENTRY_DSN` | Optional | Live GIF suggestions; error tracking. |

3. **Deploy.** On a fresh database the function creates its tables and seeds the meme catalogue on first start.
4. **Verify.** Open `https://<your-domain>/health` and expect `"status": "ok"`, `"embeddingBackend": "onnx"` and `"retrieval": "semantic"`.

**SEO site (optional second project).** Import the same repository with the root directory set to `apps/web` and `NEXT_PUBLIC_API_URL=https://<backend-domain>`. Every meme page is pre-rendered at build time, and `/api/v1/*` is proxied to the backend.

## Local development

**Requirements:** Python 3.11+ and Node.js 22+.

```bash
# API: http://localhost:8000 (Swagger at /docs)
cd backend
pip install -r requirements.txt
python seed.py
uvicorn app.main:app --reload --port 8000

# Web app: http://localhost:5173 (proxies /api to :8000)
cd frontend
npm install
npm run dev
```

Other surfaces: `cd apps/web && npm run dev` for the SEO site (`:3000`), and `cd apps/mobile && npx expo start` for mobile (set `EXPO_PUBLIC_API_URL` to your machine's LAN IP). `docker-compose up` starts the full stack with Qdrant and Redis.

### Working on the AI layer

| Task | Command (from `backend/`) |
|---|---|
| Rebuild the vector index | `python scripts/index_to_qdrant.py --recreate --skip-images` |
| Check index vs. database drift | `python scripts/index_to_qdrant.py --verify` |
| Re-export the ONNX encoder | `python scripts/export_onnx_model.py` (needs `torch`, `onnx`, `onnxscript`) |
| Refresh precomputed corpus vectors | `python scripts/build_corpus_vectors.py` (run after editing `data/memes.json`) |
| Evaluate relevance | `python scripts/evaluate.py` |

### Tests

```bash
cd backend && python -m pytest tests -q   # API, AI pipeline, security, regressions
cd frontend && npx vitest run             # components, hooks, store, accessibility
cd apps/web && npx next build             # type-check and pre-render every page
```

## Project structure

```text
memegpt/
├── api/index.py              Vercel entrypoint: exposes the FastAPI app as a function
├── backend/
│   ├── app/
│   │   ├── api/v1/           HTTP routes (search, memes, chat, auth, moderation, ...)
│   │   ├── services/         AI pipeline: embedding, ONNX encoder, search, rerank, LLM
│   │   ├── core/             cache, rate limiting, JWT, jobs, monitoring
│   │   ├── models/           request/response schemas
│   │   └── database.py       SQLAlchemy models, migrations, seeding
│   ├── data/memes.json       the curated meme catalogue
│   ├── models/minilm-onnx/   quantized encoder + precomputed corpus vectors
│   ├── scripts/              indexing, export, collection and evaluation tools
│   └── tests/                pytest suite
├── frontend/                 React + Vite web app
├── apps/web/                 Next.js SEO site
├── apps/mobile/              Expo mobile app
├── scripts/                  data collection, maintenance and ops tooling
├── project-vision/           product vision and architecture references
└── vercel.json               unified Vercel deployment config
```

## Privacy & safety

- **No account is needed** to search. Anonymous session IDs power favorites and personalisation.
- **Queries are never stored in plain text.** Search logs keep only a hash, plus latency and result counts.
- **NSFW content is excluded by default**, and moderated content is removed from every search path.
- Rate limiting, input sanitisation, strict CORS and security headers are on by default. Production refuses to start with a weak signing key.

## Roadmap

- **Catalogue growth:** from 145 curated memes toward 5,000+, through the Imgflip, Giphy and Reddit collectors with AI tagging and duplicate detection.
- **Own media CDN:** Cloudflare R2 with WebP thumbnails and MP4 variants, instead of linking to third-party image hosts.
- **Visual search:** CLIP image vectors for "find memes that look like this".
- **Languages:** Spanish, Portuguese and Hindi. The intent parser is already multilingual.
- **App stores:** EAS builds for iOS and Android.

Current status, measured gaps and the remediation plan are tracked in [`GAP-REPORT-2026-12-17.md`](GAP-REPORT-2026-12-17.md). Product vision and architecture decisions live in [`project-vision/`](project-vision/README-INDEX.md).

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow, coding standards and the definition of done.

---

<div align="center">
Built with FastAPI, React, Next.js and a transformer that understands memes.
</div>
