<div align="center">

# MemeGPT

### The meme search engine that understands what you mean.

Describe a moment in plain words. MemeGPT finds the meme that fits, in the format your platform needs.

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](#technology)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white)](#technology)
[![Transformers](https://img.shields.io/badge/Sentence--Transformers-MiniLM-FFD21E?logo=huggingface&logoColor=black)](#the-intelligence-layer)
[![ONNX Runtime](https://img.shields.io/badge/ONNX_Runtime-int8-005CED?logo=onnx&logoColor=white)](#a-transformer-on-serverless)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](#technology)
[![Next.js](https://img.shields.io/badge/Next.js-14-000000?logo=nextdotjs&logoColor=white)](#technology)
[![Vercel](https://img.shields.io/badge/Deploy-Vercel-000000?logo=vercel&logoColor=white)](#deploy)

**[▶ Watch the demo](#see-it-in-action)** · [What it does](#what-you-can-do) · [How it works](#how-it-works) · [Architecture](#architecture) · [API](#for-developers) · [Deploy](#deploy) · [Roadmap](#roadmap)

</div>

---

## See it in action

<div align="center">

**[▶ Watch the MemeGPT demo and launch story on LinkedIn](https://www.linkedin.com/posts/meet-rabadiya-073-rmdu_metaai-metaglobalaihackathon-artificialintelligence-ugcPost-7523954334313922560-b4JE/)**

*Built for the Meta Global AI Hackathon. The post walks through the product, the idea behind it and a live demo.*

[Open the post](https://www.linkedin.com/posts/meet-rabadiya-073-rmdu_metaai-metaglobalaihackathon-artificialintelligence-ugcPost-7523954334313922560-b4JE/) · [Short link](https://lnkd.in/p/dbr4g4Ek)

</div>

---

## The problem

Memes are how the internet talks. Yet finding the right one is still a scavenger hunt.

| Today | Why it hurts |
|---|---|
| **Search matches words, not moments.** | "My code works and I have no idea why" shares no keywords with the meme everyone knows fits it. |
| **Every platform wants a different file.** | WhatsApp wants a GIF, Instagram an image, Discord a WebP, Reels an MP4. The same meme has to be found again for each. |
| **The perfect reply arrives too late.** | People scroll through saved folders and GIF pickers for minutes. By then the conversation has moved on. |

## The product

**MemeGPT turns a sentence into the right meme in about a tenth of a second.** It reads *meaning* and *emotion*, not keywords. A transformer model maps your words and every meme in the catalogue into the same semantic space, so situations match even when they share no vocabulary.

> **You type:** *"the server is on fire but I'm calm"*
> **MemeGPT returns:** This Is Fine, ranked first, with the image, GIF and share link ready.

### Built for

- **Everyday chatters:** the perfect reaction while the conversation is still happening.
- **Creators and social teams:** on-brand, on-format memes for posts, Reels and stories.
- **Community managers:** fast, tone-aware replies for Discord, Slack and forums.
- **Developers and platforms:** a meme-intelligence API to embed in chat apps, bots and keyboards.

---

## What you can do

### 🧠 Search by situation
Write the moment as you'd tell a friend, in up to 2,000 characters. MemeGPT works out the situation, the tone and the emotion, then ranks the catalogue by how well each meme *fits*, not how many words it shares.

### 💬 Refine like a conversation
Don't retype. Steer the results:

- *"more sarcastic"*
- *"something wholesome instead"*
- *"like the second one, but as a GIF"*

The session remembers what you've seen and re-ranks around your feedback.

### 🎭 Match the mood
An emotion model reads joy, sadness, anger, fear, surprise and disgust in your words and favours memes with the matching tone. The detected emotion is shown with every result set.

### 🖼️ Get it in the right format
Every meme carries its image, GIF, MP4 and WebP variants. Choose a preferred format and matches move up, without hiding a better meme that only exists as an image.

### 📋 Copy, download, share
Copy to clipboard in one click, download the file, or share a permanent `/meme/<name>` link that unfurls with a rich preview on every major platform.

### 🔥 Discover what's trending
Trending is earned, not curated: rankings come from real copies, downloads, shares and votes, with time decay so the feed stays fresh.

### ⭐ Build your library
Save favourites, organise named collections and revisit your history, without creating an account. Sign in to keep them across devices.

### 👍 Teach it your taste
Votes and actions feed a popularity signal, and in-session personalisation gently promotes the categories you engage with.

### 🛡️ Stay safe
NSFW content is excluded by default. Anyone can flag a meme; moderators review a queue; removed content disappears from every search path immediately.

---

## How it works

Every query passes through a six-stage pipeline built to be fast, explainable and impossible to take fully offline.

```mermaid
flowchart LR
    Q["Your sentence"] --> C{"Cached?"}
    C -- yes --> R["Results"]
    C -- no --> I["Intent<br/>LLM or rules"]
    C -- no --> E["Emotion<br/>DistilRoBERTa"]
    I --> T["Enriched query"]
    E --> T
    T --> V["Embed<br/>MiniLM-L6-v2 · 384-d"]
    V --> S["Retrieve<br/>cosine top-k"]
    S --> K["Re-rank<br/>meaning · keywords · emotion<br/>popularity · format"]
    K --> D["De-duplicate<br/>+ personalise"]
    D --> R
```

| Stage | What happens |
|---|---|
| **1. Understand** | The query is sanitised; intent (situation, tone, keywords, categories) and emotion are extracted in parallel. |
| **2. Embed** | The enriched query becomes a normalised 384-dimensional vector. Each meme is embedded from its name, dialogue, explanation, keywords, categories and emotions. |
| **3. Retrieve** | Nearest neighbours by cosine similarity, from Qdrant when configured, otherwise from a vectorised in-process index. |
| **4. Re-rank** | A composite score blends semantic similarity, keyword overlap, emotion affinity, popularity, recency and format preference. |
| **5. Refine** | Name variants of the same meme collapse into one result; session signals add a gentle personal boost. |
| **6. Respond** | Ranked memes with confidence scores, detected emotion and resolved media, cached for repeat queries. |

### The intelligence layer

| Model | Role | Why this model |
|---|---|---|
| **`sentence-transformers/all-MiniLM-L6-v2`** | Semantic embeddings for queries and memes | Strong semantic quality at 384 dimensions; small and fast enough for CPU and serverless. |
| **`j-hartmann/emotion-english-distilroberta-base`** | Emotion classification | Seven-class emotion trained on diverse text; drives tone-aware ranking. |
| **Groq · `llama-3.1-8b-instant`** | Structured intent extraction | Returns situation, tone and keywords as JSON at very low latency. |
| **CLIP · BLIP · Tesseract OCR** | Offline catalogue enrichment | Describes images and reads caption text so every meme is searchable by meaning. |

### A transformer on serverless

A standard PyTorch install weighs about a gigabyte, far beyond a serverless function's limits. MemeGPT keeps the same model and changes how it runs:

- **Quantised ONNX encoder.** MiniLM is exported to an int8, per-channel quantised ONNX graph: **23 MB**, with **0.992 cosine agreement** with the original model, run by ONNX Runtime with no PyTorch at all.
- **Precomputed catalogue vectors.** Meme embeddings are computed at build time and keyed by a fingerprint of each meme's text and of the model. A cold start loads them instead of re-embedding the catalogue; any edited meme is re-embedded automatically.
- **Same answers everywhere.** Containers and local machines use full PyTorch, serverless uses ONNX, and both produce the same rankings.

### Graceful degradation, by design

No single dependency can take search down. `GET /health` reports exactly which mode is live.

| If this is unavailable… | MemeGPT falls back to… |
|---|---|
| LLM intent service | A multilingual rule-based parser |
| Vector database | Exact in-process semantic search |
| Transformer runtime | Weighted keyword retrieval |
| Redis | In-memory cache and rate limiting |
| Live GIF and trend feeds | The curated catalogue, under a strict 0.8 s budget |

---

## Architecture

```mermaid
flowchart TB
    subgraph Experiences
        SPA["Web app<br/>React 19 · Vite"]
        WEB["SEO site<br/>Next.js 14"]
        MOB["Mobile<br/>Expo · React Native"]
        DEV["Partner apps<br/>REST API"]
    end

    subgraph Edge["Vercel"]
        CDN["Global CDN<br/>static app + pre-rendered pages"]
        FN["Python function<br/>FastAPI"]
    end

    SPA --> CDN
    WEB --> CDN
    SPA -- "/api" --> FN
    WEB -- "/api/v1" --> FN
    MOB --> FN
    DEV --> FN

    FN --> DB[("PostgreSQL")]
    FN -. optional .-> QD[("Qdrant")]
    FN -. optional .-> RD[("Redis")]
    FN -. optional .-> LLM["Groq LLM"]
    FN --> MEDIA["Media CDNs"]
```

| Layer | Responsibility |
|---|---|
| **API** | Versioned REST under `/api/v1`, strict validation, tiered rate limiting, structured logging, security headers and a uniform error envelope. |
| **AI services** | Embedding (PyTorch or ONNX), emotion, intent, retrieval, re-ranking, conversational refinement and recommendation orchestration. |
| **Data** | Memes, users, API keys, votes, feedback, favourites, collections, moderation flags and privacy-safe search analytics. |
| **Web app** | Chat-style search, trending, favourites, stats and admin console; installable PWA with light and dark themes. |
| **SEO site** | A statically generated page for every meme, category hubs, a blog, sitemap and structured data, so the catalogue is discoverable from search engines. |
| **Mobile** | Native search, trending and library, with offline cache, push notifications and the system share sheet. |

---

## For developers

MemeGPT is an API first. Every surface above is a client of the same public endpoints, documented interactively at `/docs` (Swagger) and `/redoc`.

```http
POST /api/v1/search
Content-Type: application/json

{ "query": "my code worked locally but fails in production", "limit": 5, "format_preference": "gif" }
```

```jsonc
{
  "success": true,
  "detected_emotion": "fear",
  "results": [
    {
      "name": "This Is Fine Dog in Fire",
      "confidence": 0.91,
      "image_url": "https://…",
      "gif_url": "https://…",
      "share_url": "https://…/meme/this-is-fine-dog-in-fire"
    }
  ],
  "response_time_ms": 84
}
```
*(Response abbreviated.)*

| Capability | Endpoint |
|---|---|
| Semantic search | `POST /api/v1/search` |
| Conversational refinement | `POST /api/v1/chat/refine` |
| Browse and look up | `GET /api/v1/memes` · `GET /api/v1/memes/{slug}` |
| Trending | `GET /api/v1/trending` |
| Feedback and votes | `POST /api/v1/feedback` · `POST /api/v1/vote` |
| Library | `/api/v1/favorites` · `/api/v1/collections` |
| Accounts and API keys | `/api/v1/auth/*` (email, Google, GitHub; JWT access and refresh tokens) |
| Moderation | `POST /api/v1/moderation/flag` |
| Health and mode | `GET /health` |

Authentication uses tiered API keys, so a free integration and a high-volume partner run on the same API with different limits.

---

## Technology

| Domain | Stack |
|---|---|
| **AI and ML** | Sentence-Transformers · Hugging Face Transformers · ONNX Runtime (int8) · DistilRoBERTa · Groq Llama 3.1 · CLIP · BLIP · Tesseract |
| **Backend** | Python 3.12 · FastAPI · Pydantic v2 · SQLAlchemy 2 · Alembic · JWT · bcrypt · NumPy |
| **Search and data** | PostgreSQL · Qdrant · Redis / Upstash |
| **Web** | React 19 · Vite · TypeScript · Zustand · TanStack Query · React Hook Form · Framer Motion |
| **SEO site** | Next.js 14 App Router · Tailwind CSS |
| **Mobile** | Expo · React Native · Expo Router |
| **Platform** | Vercel · GitHub Actions · Sentry · Docker |

## By the numbers

| | |
|---|---|
| **~100 ms** | Warm search latency on the serverless runtime |
| **~4 s** | Cold start, including model load and catalogue seeding |
| **23 MB** | Quantised transformer, down from ~1 GB with PyTorch |
| **0.992** | Agreement between the quantised and original model |
| **384** | Embedding dimensions per meme and query |
| **166** | Pages pre-rendered by the SEO site at build time |
| **4** | Surfaces on one API: web, SEO site, mobile, partners |

## Trust, privacy and safety

- **No account needed to search.** Anonymous sessions power favourites and personalisation.
- **Queries are never stored in plain text.** Analytics keep only a hash, latency and result counts.
- **Safe by default.** NSFW content is excluded, and moderated content is removed from every path.
- **Hardened API.** Rate limiting, input sanitisation, strict CORS and security headers by default; production refuses to start with a weak signing key.

---

## Deploy

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/rabadiyameet073/Meme-Gpt)

The repository deploys as **one Vercel project**: the web app is served from the global CDN, and the complete FastAPI backend, transformer included, runs as a Python function. On first start it creates its schema and seeds the meme catalogue by itself.

| Variable | | Purpose |
|---|---|---|
| `SECRET_KEY` | **Required** | Token signing key, 64 random hex characters. |
| `APP_ENV` | **Required** | `production` |
| `DATABASE_URL` | Recommended | PostgreSQL for persistent accounts, favourites, votes and admin edits. Without it, search, trending and browsing work from a fresh catalogue copy on each instance. |
| `GROQ_API_KEY` | Optional | LLM intent understanding. |
| `QDRANT_URL` · `QDRANT_API_KEY` | Optional | Managed vector search at catalogue scale. |
| `REDIS_URL` | Optional | Shared cache and rate limits across instances. |
| `GIPHY_API_KEY` · `SENTRY_DSN` | Optional | Live GIF suggestions; error monitoring. |

After deploy, `/health` should report `"status": "ok"`, `"embeddingBackend": "onnx"` and `"retrieval": "semantic"`.

The Next.js SEO site deploys as a second project from `apps/web`, with `NEXT_PUBLIC_API_URL` pointing at the API.

---

## Roadmap

| Horizon | Milestone |
|---|---|
| **Now** | Semantic search, conversational refinement, emotion-aware ranking, multi-format media, trending, library, moderation, unified Vercel deployment |
| **Next** | Catalogue growth from 145 curated memes to 5,000+ through automated Imgflip, Giphy and Reddit pipelines with AI tagging and duplicate detection |
| **Next** | Owned media CDN on Cloudflare R2 with WebP thumbnails and MP4 variants |
| **Later** | Visual search ("find memes that look like this") with CLIP image vectors |
| **Later** | Spanish, Portuguese and Hindi |
| **Later** | iOS and Android store releases; keyboard and chat-app integrations |

A measured assessment of the current build, its gaps and the remediation plan is published in [`GAP-REPORT-2026-12-17.md`](GAP-REPORT-2026-12-17.md). Product vision and architecture decisions live in [`project-vision/`](project-vision/README-INDEX.md).

## Repository

| Path | Contents |
|---|---|
| `backend/` | FastAPI service, AI pipeline, data models, catalogue and quantised model |
| `frontend/` | React web app |
| `apps/web/` | Next.js SEO site |
| `apps/mobile/` | Expo mobile app |
| `api/` | Serverless entry point |
| `project-vision/` · `docs/` | Vision, specifications and architecture references |

## Contributing

Contributions are welcome, from new memes and better tags to ranking research and new integrations. Read [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow, standards and definition of done.

---

<div align="center">

**Built by [Meet Rabadiya](https://www.linkedin.com/in/meet-rabadiya-073-rmdu/)** · [See the launch post](https://www.linkedin.com/posts/meet-rabadiya-073-rmdu_metaai-metaglobalaihackathon-artificialintelligence-ugcPost-7523954334313922560-b4JE/)

*MemeGPT: say anything, get the perfect meme.*

</div>
