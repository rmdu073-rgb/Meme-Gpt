# MemeGPT — Full Gap Report: Vision vs. What Is Built

**Date:** 2026-12-17
**Scope:** whole repository: `backend/`, `frontend/`, `apps/web/`, `apps/mobile/`, `api/`, `scripts/`, CI, config, and every documentation track (`md files/`, `project-vision/`, `.planning/`, root audit and gap reports).
**Supersedes:** `GAP-ANALYSIS-2026-10-31.md`, which is still accurate on method but stale on numbers. Nine of its defects have since been fixed (see §6).
**Method:** each claim below comes from running code, a database query, a filesystem listing, a test run or an HTTP probe on 2026-12-17, never from another document. Where a cause is inferred rather than observed, the text says so.

---

## 0. Verdict in one screen

| Question | Answer |
|---|---|
| What are you building? | An AI meme search engine: describe a life situation in free text and get the best-fitting meme in the right format (GIF/PNG/MP4/WebP) in under 1.5 s, served on a web app, an SEO site and a mobile app. |
| How much code exists? | A lot. 346 API routes, 84 backend services, 155 backend test files, a 62-file React SPA, a 13-page Next.js site and a 6-screen Expo app. |
| Does the engineering hold together? | Yes. 808 of 809 backend tests pass, the 38/38 frontend tests pass, and `tsc` plus `vite build` and `apps/web` `tsc` are clean. |
| Does the **product** do its one job well today? | **No.** With the default settings every client sends, search returns the same 3 of 6 memes for any query (§3.1). |
| Is it deployed? | **No.** There is no `.env` file, 0 of 11 cloud credentials are set, and the Vercel deployment work is uncommitted. |
| How far from the vision? | About **80 % of the planned features are coded**, but only about **35 % product-ready**: corpus is 2.9 % of target, the vector index is not built from the real data, there is no CDN, nothing is deployed, and there is no image AI or LLM in the live path. |
| Biggest risk | Volume of code and documentation that makes the project *look* finished. 242 of 346 routes serve documentation about the project, and 51 hardcoded "VERIFIED/COMPLETED" attestations remain in services. |

**Maturity level:** an advanced prototype, or "feature-complete alpha". The architecture and code breadth are at production level. The data, the deployment and the quality of the core feature are at prototype level.

---

## 1. What you are building (your expectation, consolidated)

Drawn from `project-vision/01–05`, `md files/basic things of project*`, `md files/documentation/` (151 files) and `.planning/`.

### 1.1 Product
- **One-liner:** "Say anything. Get the perfect meme." Free, anonymous, no signup.
- **Problems solved:** keyword search on Giphy/Tenor is about 20 % relevant; users spend 2–10 minutes hunting for a meme; every platform wants a different format; nothing understands a pasted conversation.
- **Personas:** students on mobile (WhatsApp), developers on Slack (and on the API), creators who need HQ PNG/MP4, and marketers.
- **P0 features:** AI situation search, emotion detection, multi-format output, copy/download/share, trending, suggestion chips, feedback voting, SEO meme pages.
- **P1 features:** accounts (OAuth), API keys and tiers, moderation queue, analytics.
- **P2 features:** multi-turn chat refinement, collections sync, mobile parity, reverse image search, i18n (ES/PT/HI).
- **Explicitly out of scope:** a meme editor, a social feed, public uploads, and payments before P4.

### 1.2 Targets you set yourself
| Metric | Target |
|---|---|
| Corpus | 5,000 memes at launch, 50k later |
| Relevance | P@5 > 0.70, MRR > 0.80, thumbs-up > 75 %, zero-result < 5 % |
| Latency | P50 about 560 ms, P95 < 1.5 s, cached about 15 ms |
| Users | 1k DAU at M3, 10k at M6, 50k at Y1 |
| Cost | $0/month up to 10k DAU (free tiers only) |
| Uptime | 99.5 % |
| SEO | 10k+ programmatic `/meme/[slug]` pages |

### 1.3 Intended system design (as documented)

```mermaid
flowchart LR
  subgraph Clients
    SPA[Vite SPA<br/>app.memegpt.com]
    WEB[Next.js SEO site<br/>memegpt.com]
    MOB[Expo mobile]
  end
  SPA & WEB & MOB --> API[FastAPI /api/v1<br/>CORS→rate-limit→log→errors]
  API --> CACHE[(Upstash Redis<br/>result cache + rate limits)]
  API --> LLM[Groq llama-3.1-8b<br/>intent JSON]
  API --> EMB[MiniLM 384d + DistilRoBERTa emotion]
  API --> VDB[(Qdrant Cloud<br/>text 384 / image 512 / combined 896)]
  API --> DB[(Postgres prod / SQLite dev)]
  API --> CDN[Cloudflare R2 CDN<br/>gif/png/mp4/webp/thumb]
  subgraph Offline indexing weekly
    COL[Collect: Imgflip/Reddit/Giphy/Tenor] --> CLEAN[Clean + dedup + NSFW] --> ENR[OCR + BLIP caption + LLM tags] --> VEC[MiniLM + CLIP vectors] --> VDB
    CLEAN --> CDN
  end
```

**The search request is meant to work like this:** validate and sanitise → cache lookup → LLM intent **in parallel with** emotion detection → enriched query text → MiniLM embedding → Qdrant top-15 with filters and a threshold cascade (0.45→0.35→0.2) → composite rerank (`cosine + 0.15·primary-emotion + 0.08·secondary + 0.10·popularity + 0.05·format`) → top-5 plus alternatives → cache for 1 h → log asynchronously (hashed query, no PII).

**The feedback flywheel is meant to work like this:** view 0.1, click 0.5, copy 1, download 2, share 3, thumbs-up 2, thumbs-down −1 → a weekly popularity job and an hourly trending job feed back into ranking.

---

## 2. What is actually built (inventory, verified today)

| Surface | What exists | Size |
|---|---|---|
| **Backend** `backend/app` | FastAPI app (`main.py` 517 lines), 33 routers, 84 services, core (cache, rate limit, JWT, jobs, monitoring), SQLAlchemy models | 144 files, **346 routes** |
| Backend: **product** routes | search, memes, download, trending, categories, stats, feedback/vote/export, favorites, collections, chat refine, auth (register/login/refresh/OAuth Google+GitHub/API keys), moderation (flag/queue/review/classify), admin, users, share, chips, sitemap, health, webhooks, privacy | **~104 routes** |
| Backend: **documentation-serving** routes | appendix, deployment, development, faq, features, marketing, mobile, project_management, rate_limiting, references, security, testing, troubleshooting, validation, developer | **242 routes (70 %)** |
| **DB** (SQLite `backend/memegpt.db`) | 13 tables: memes, users, search_logs, meme_usage, meme_votes, favourite_memes, meme_flags, saved_memes, feedback, api_keys, device_tokens, admin_audit_logs, dmca_notices | 145 memes, 0 users, 0 search logs |
| **AI** | MiniLM embeddings ✅, DistilRoBERTa emotion ✅ (e.g. `sadness 0.935`), rule-based intent ✅, Groq intent (code only: `groq` not installed, no key), CLIP text tower ✅, BLIP/OCR (code only: `pytesseract` not installed, never run on data), rerank + personalised rerank ✅, in-process lexical/semantic fallback ✅ | — |
| **Vector index** | Embedded Qdrant at `backend/qdrant_storage`, named vectors text/image/combined | **8 points, all test fixtures** (§3.2) |
| **Vite SPA** `frontend/` | React 19, Zustand, TanStack Query, RHF; tabs Chat/Search/Trending/Favorites/Stats/Admin plus detail/about/privacy; PWA; 3D canvas; new `MemeMedia` fallback component (uncommitted) | 62 files, 38 tests, 450 kB main bundle (140 kB gz) |
| **Next.js** `apps/web/` | 13 pages: landing, about, blog (+[slug]), download, features, privacy, app/search/library/trending, `/meme/[slug]` (with `generateStaticParams`), `/memes/[category]`; sitemap fails loudly | 63 files, `tsc` clean |
| **Mobile** `apps/mobile/` | Expo Router: tabs index/trending/library + `meme/[id]`; offline cache and push hooks now wired; assets present | 28 files; never built; `eas.json` still has `your@email.com` / `YOUR_APP_ID` |
| **Vercel** (uncommitted) | `api/index.py` ASGI entrypoint, root `vercel.json` rewrites, lean root `requirements.txt`, `/tmp` SQLite copy, auto-seed, serverless guards, `test_vercel_deployment.py` | 21 modified + 7 new files |
| **Data/scripts** | 26 root scripts + 14 backend scripts (collectors, preprocess, embed, index, R2 upload, thumbnails, evaluate, migrate) | `data/raw`, `data/processed`, `data/embeddings` hold 1 placeholder file each |
| **CI** | 10 workflows: ci, ci_cd, test, deploy, cron, health_check, index, security, trending, weekly_reindex; `dependabot.yml` | Not run in this audit |
| **Docs** | about 250 Markdown files across 8 tracks | See §7 |

---

## 3. Evidence collected today

### 3.1 Live search quality: the core feature is broken by default ❌
Ten varied queries went through the real ASGI app with default settings. Only **6 distinct memes** came back across 30 slots, and *Distracted Boyfriend* and *Confused Vincent Vega* appeared in 9 of 10 queries:

| Query | Top 3 returned (default `gif`) | Top 3 with `format_preference: "any"` |
|---|---|---|
| the server is on fire but I am calm | Confused Vincent Vega, Distracted Boyfriend, Wholesome Doggo Hug | **This Is Fine Dog in Fire**, Wholesome Bob Ross, Disaster Girl |
| surprised by an obvious outcome | Confused Vincent Vega, Distracted Boyfriend, Wholesome Doggo Hug | **Surprised Pikachu Face**, Surprised Pikachu, Wholesome Bob Ross |

**Root cause (verified):** only 6 of 145 memes have a `gif_url`. Every client defaults to `gif`, and so does the backend itself:
- `backend/app/api/v1/search.py:115`: `fmt_pref = body.format_preference or "gif"`
- `frontend/src/lib/store.ts:24`, `frontend/src/hooks/useFormatPreference.ts:6-8`, `frontend/src/components/ChatTab.tsx:41`
- `apps/web/lib/api.ts:163-164`

The vector search treats format as a **hard filter**, so the default user experience searches 4 % of the catalogue. With `any`, retrieval is good. That means the retrieval engine itself works; the defaults break it.

### 3.2 Running the test suite overwrites the real vector index ❌
`backend/qdrant_storage` holds 8 points (*First Try Success*, *Cancelled Flight Rage*, *Monday Blues*…). None of them exist in `memegpt.db`; they come from `tests/conftest.py:74`. The collection's last-write time matches the pytest run made during this audit. **The tests are not isolated from the developer's on-disk Qdrant**, so every `pytest` run destroys the real index. Search still returns real memes only because the DB-augment and fallback paths cover for it. Related: `indexed_at` is still NULL for 145 of 145 memes, so there is no bookkeeping for which memes are indexed.

> ⚠️ Action for you: after the fix in §5 (G2), rebuild with `cd backend; python scripts/index_to_qdrant.py --skip-images`.

### 3.3 Tests and builds ✅
| Check | Result |
|---|---|
| Backend `pytest tests` | **808 passed, 1 failed** (282 s). The failure is `test_feature_chat_refinement.py::test_multi_turn_flow_end_to_end`, which **passes alone**, so it is order-dependent and flaky |
| Frontend `vitest run` | 38/38 passed (7 files) |
| Frontend `tsc --noEmit` and `vite build` | clean; main chunk 450 kB / 140 kB gz |
| `apps/web` `tsc --noEmit` | clean (`next build` not run) |
| Mobile | not built (no EAS credentials) |

### 3.4 Latency
- The first requests in a fresh process took 3.4–4.9 s (model warm-up and first live-media calls).
- A warm request took about 1.0 s of main-thread time in a profiled run. Individual stages measured warm: embed 16 ms, emotion 36 ms, rule intent about 1 ms, CLIP text 2 ms.
- This meets the 1.5 s P95 target only when warm. On serverless every cold start pays the warm-up, and the target is missed.

### 3.5 Media URLs ✅ (fixed in the uncommitted work)
All 151 media URLs return HTTP 200 with an image content-type (145 images, 6 GIFs). There are 0 NULL images and 0 fake `cdn.memegpt.com` URLs. However, **144 of them are hot-linked from `i.imgflip.com`** and 6 from Giphy. You have no CDN of your own, no thumbnails, no WebP and no MP4.

### 3.6 Vercel lean runtime simulation ⚠️
I ran the app with `sentence_transformers`, `torch`, `transformers` and `qdrant_client` removed, which matches the root `requirements.txt` used for Vercel:
- It boots, health is `ok` and reports `qdrant: db_fallback`, and search answers through lexical fallback.
- Obvious queries still work (*This Is Fine*, *Surprised Pikachu*). Semantic queries degrade: "exam tomorrow and I have not studied" returns **One Does Not Simply** because of the shared word "not".
- It logs `ERROR qdrant_client package not installed` **several times per request**, which will drown the Vercel logs.
- **In other words, the Vercel deployment as currently designed ships keyword search, not the AI search the product promises.**

### 3.7 Configuration
There is no `.env` and no `backend/.env`. These are all unset: `GROQ_API_KEY`, `QDRANT_URL`, `REDIS_URL`, `UPSTASH_*`, `R2_*`, `GIPHY_API_KEY`, `SENTRY_DSN`, `DATABASE_URL`, `SECRET_KEY`, `GOOGLE_*`, `GITHUB_*`. The app generates an ephemeral `SECRET_KEY` with a warning, so tokens do not survive restarts. Locally, `groq`, `apscheduler` and `pytesseract` are not installed.

---

## 4. Maturity scorecard: target vs. current

Ratings: **Coded** = how much of the planned code exists. **Real** = how much works end-to-end against real data and infrastructure today.

| Area | Vision target | Current state | Coded | Real |
|---|---|---|---|---|
| Search API and pipeline | 6-stage AI pipeline <1.5 s | All stages coded; default `gif` filter breaks relevance; no LLM in live path | 95 % | 40 % |
| Retrieval relevance | P@5 > 0.7 | Good with `any`, broken with the default; eval set exists but no gate | 85 % | 35 % |
| Corpus | 5,000 memes, all formats | 145 memes (2.9 %), 7 near-duplicate pairs, 6 GIFs, 0 MP4/WebP | 70 % (scripts) | 3 % |
| Vector index | Qdrant Cloud, 3 vectors | Local only, 8 fixture points, image/combined vectors never built | 90 % | 5 % |
| Image AI (BLIP/CLIP/OCR) | Every meme captioned and visually embedded | Services exist, never run on data | 80 % | 0 % |
| LLM intent (Groq) | Intent JSON on every search | Rule fallback only (no key, package absent) | 90 % | 0 % |
| Cache and rate limits | Upstash shared | In-memory per process | 95 % | 30 % |
| Media / CDN | R2 + WebP thumbs | Hot-linked imgflip URLs | 70 % | 20 % |
| Auth / RBAC / API keys | OAuth + JWT + tiers | Coded and tested; no OAuth apps registered | 90 % | 40 % |
| Moderation | Flag→queue→review→excluded | Coded, filter in both paths | 90 % | 50 % |
| Vite SPA | 6 tabs, PWA, a11y | Built, tested, polished | 95 % | 75 % |
| Next.js SEO site | 10k SSG pages, JSON-LD | 13 routes, SSG wired; only 145 slugs to render | 85 % | 30 % |
| Mobile | Store-submitted Expo app | Screens and hooks done; never built; placeholder EAS submit | 80 % | 10 % |
| Deployment | Live on custom domains | Nothing deployed; Vercel work uncommitted | 70 % | 0 % |
| Observability | Sentry + uptime + KPI dashboard | Code wired, no DSN, no monitors | 75 % | 5 % |
| Testing | Unit + eval gate + E2E + coverage | 846 passing tests; no coverage gate, no E2E, 1 flaky test, tests mutate dev state | 75 % | 60 % |
| Documentation | Single source of truth | 250 files across 8 tracks that contradict each other; README describes the v1 app | 100 %+ | 30 % (trustworthy share) |
| **Overall** | | | **≈ 80 %** | **≈ 35 %** |

---

## 5. The gaps, ranked

Each gap lists evidence, impact, fix and solo effort.

### 🔴 P0: blocks the product promise

**G1. Default format filter collapses search to 6 memes.**
- *Evidence:* §3.1.
- *Impact:* the headline feature returns the same memes for every query.
- *Fix:*
  1. Change the default to `any` in `search.py:115`, `store.ts`, `useFormatPreference.ts`, `ChatTab.tsx` and `apps/web/lib/api.ts`.
  2. Make format a **ranking boost**, not a filter. Filter only when ≥ `limit` candidates have that format, otherwise relax, mirroring what `_augment_from_db` already does.
  3. Add a regression test: 10 different queries must yield ≥ 15 distinct memes.
- *Effort:* 0.5 d.

**G2. Tests overwrite the developer's Qdrant index, and the index is never in sync with the DB.**
- *Evidence:* §3.2; `indexed_at` is 0/145.
- *Fix:*
  1. Point `QDRANT_LOCAL_PATH` at a `tmp_path` in `conftest.py`, or use `:memory:`.
  2. Write `indexed_at` on upsert.
  3. Add `index_to_qdrant.py --verify` that fails when the DB count differs from the point count or when the ID sets differ.
  4. Rebuild the index.
- *Effort:* 0.5 d.

**G3. Corpus is 2.9 % of target and not format-complete.**
- *Evidence:* 145 memes, all `master_catalog`; 6 GIFs; 0 MP4/WebP/thumbs; 7 near-duplicate pairs (*Surprised Pikachu* and *Surprised Pikachu Face*, *One Does Not Simply* ×2, *Roll Safe* ×2, …) that both appear in the same top-3.
- *Fix:*
  1. Run the Imgflip, Giphy and Reddit collectors.
  2. Dedupe by perceptual hash and by normalised name.
  3. Enforce `slug` uniqueness on canonical names.
  4. Add a `result dedupe` step in rerank.
  5. Reach 1,000 curated memes first. Your own anti-goal says "a 500-meme accurate index beats a 50k noisy one".
- *Effort:* 2–3 d plus collection runs.

**G4. Nothing is deployed, and the deploy work is not committed.**
- *Evidence:* no `.env`; 0/11 keys set; 21 modified and 7 untracked files; `.planning` plans 01-01…01-03 all unticked even though most of the work is in the tree.
- *Fix:* commit the Vercel phase (after G1/G2), create the env vars, and deploy a preview.
- *Effort:* 1 d once accounts exist.

**G5. Architecture conflict: an ML-heavy backend vs. a serverless bundle limit.**
- *Evidence:* §3.6. The lean Vercel runtime has no embedding model and no Qdrant, so it serves lexical search plus an ERROR log line on every request.
- *Impact:* the deployed product would not be the AI product. **This is a decision, not a bug** (see §8.2).
- *Effort:* 0.5–2 d depending on the option chosen.

### 🟠 P1: correctness, trust and cost

**G6. 70 % of the API surface is documentation.**
- *Evidence:* 242/346 routes; 51 hardcoded `"passed"/"verified": True` / `"COMPLETED"/"VERIFIED"` attestations remain (down from 91).
- *Impact:* bloats cold start, OpenAPI, tests and the attack surface, and misleads audits.
- *Fix:* gate those routers behind `DOCS_ENABLED` (default off in prod), move their tests to `tests/docs/`, and replace the attestations with computed checks or delete them.
- *Effort:* 1.5–2 d.

**G7. No media ownership.**
- *Evidence:* 100 % hot-linked from third parties.
- *Impact:* a third party can rate-limit, delete or block hot-linking at any time. There are no thumbnails for fast grids and no MP4/WebP, even though that is a P0 feature.
- *Fix:* R2 bucket plus `upload_to_r2.py` plus `generate_thumbnails_full.py`; `cdn_service` prefers the R2 URL and falls back to the origin.
- *Effort:* 1 d.

**G8. The visual AI has never run.**
- *Evidence:* image/combined vectors are empty, `pytesseract` is absent, and `data/raw` is empty.
- *Impact:* the "8-layer index" moat and reverse image search are claims, not features.
- *Fix:* run BLIP+CLIP+OCR offline over the corpus once. Otherwise remove the `image`/`combined` vectors from the collection and stop advertising them.
- *Effort:* 0.5–1 d.

**G9. The LLM is not in the live path.**
- *Evidence:* `groq` is not installed and there is no key, so every search uses rule intent. The cost of that is unknown because no eval was run with and without the LLM.
- *Fix:* install it, set the key, and run `evaluate.py` both ways. Keep the LLM only if P@5 improves enough to justify about 300 ms.
- *Effort:* 0.5 d.

**G10. The quality gates don't gate.**
- *Evidence:* no coverage config, no E2E (Playwright), the eval set is not wired to CI, there is 1 flaky test, and tests mutate dev state (G2).
- *Fix:* add `pytest-cov` with a threshold, a relevance eval in CI (fail if P@5 drops below the baseline), 1 Playwright smoke per frontend, and fix the order dependence.
- *Effort:* 1.5 d.

**G11. Documentation drift.**
- *Evidence:* `README.md` still describes the v1 app (SQLite + TF-IDF, `/api/analyze`, "520+ memes", 6-tab `App.tsx`). `project-vision/` cites 179 points and 195 memes. `completion_fixes/00` claims 15/15 done. There are 8 overlapping doc tracks.
- *Fix:* see §7.
- *Effort:* 1 d.

### 🟡 P2: operational hygiene

| ID | Gap | Fix |
|---|---|---|
| G12 | 10 CI workflows, 4 of which overlap on "run tests" (`ci`, `ci_cd`, `test`, `deploy`) | Collapse to `ci.yml` + `deploy.yml` + scheduled jobs |
| G13 | Redis in-memory only, so the cache and rate limits are per-instance (meaningless on serverless) | Upstash `REDIS_URL` |
| G14 | No Sentry DSN, no uptime monitor, no KPI dashboard despite a full spec (§1.9 of the vision) | Set the DSN and a health monitor, and add a `/stats` panel for P95 and zero-result rate |
| G15 | Version ranges, not pins (`fastapi>=0.111,<1`, etc.) in both requirements files | Lock with `pip-compile` / `uv lock` |
| G16 | `prisma/` is still present and imported nowhere | Delete it |
| G17 | Mobile never built; EAS submit placeholders | Fill `eas.json`, `eas build --profile preview` |
| G18 | No i18n, no retraining or popularity-recalc job beyond `jobs/retention.py` | Defer i18n; schedule popularity and trending through Vercel Schedules or cron |
| G19 | `/health` reports `version 1.0.0` while the app is `2.0.0`; Pydantic class-config deprecations | One version constant; migrate to `ConfigDict` |
| G20 | Personal-rerank and feedback loop untestable in practice (0 search logs, 0 users) | Becomes real once deployed; add a dashboard query |

---

## 6. Fixed since the 2026-10-31 audit (do not regress)

| Former gap | Now |
|---|---|
| `services/api/` duplicate backend | Deleted (commit `ad04783`) |
| D-5 mobile assets missing | `icon`, `adaptive-icon`, `splash`, `favicon`, `notification-icon` present |
| D-10 offline/push hooks unused | Wired in `_layout.tsx` and `useMemeSearch.ts` |
| D-12 `/meme/[slug]` not SSG | `generateStaticParams` present |
| N-1 `moderation_status` missing from vector payload | Present in `search_service.py` |
| N-2/N-3 fake CDN and NULL images | 0 fake, 0 NULL, 151/151 URLs return 200 |
| N-7 worker-count contradiction | `--workers 1` everywhere |
| N-9 known default `SECRET_KEY` | No default; weak keys rejected; ephemeral key in dev |
| N-12 sitemap silently empty | Throws in strict mode |
| Dependency scanning absent | `dependabot.yml` + `security.yml` |
| Attestations 91 | 51 (still not 0) |

---

## 7. Documentation: what you have and what to keep

| Track | Files | Status | Keep? |
|---|---|---|---|
| `project-vision/` (5 + index) | 6 | Best summary of intent; numbers stale | **Keep as the single source of truth**; update the numbers |
| `GAP-REPORT-2026-12-17.md` (this file) | 1 | Current status | Keep; re-score each release |
| `.planning/` (GSD phase 01) | 7 | Active work plan | Keep; tick the plans as you commit |
| `md files/documentation/` | 151 | Generated from `prompt.md`; generic "enterprise" expansion | Archive |
| `md files/basic things of project*` v1 + v2 | 10 | Original design docs | Archive (historical) |
| `md files/completion_fixes/`, `upgraded_docs/`, `gap/` (+ guides and reports) | ~70 | Three competing checklists claiming completion | Archive; superseded |
| `GAP-ANALYSIS-2026-10-30/31.md`, `AUDIT-REPORT-2026-10-30.md` | 3 | Historical audits | Move to `docs/history/` |
| `README.md` | 1 | **Wrong** (v1 description) | Rewrite from §2 of this file |

**Rule:** one status document, one vision folder, one active plan. Everything else is history and goes in `docs/history/`.

---

## 8. Target system design (what "done" should look like)

### 8.1 Design principles for this project
1. **Right-size for the corpus.** At 5k memes × 384 floats (about 7.5 MB), brute-force cosine in NumPy takes about 1 ms. A vector database only starts paying for itself beyond roughly 100k vectors or with multiple writers. Keep Qdrant behind `search_service` as an option, not a dependency.
2. **The DB is the source of truth; everything else is derived.** Vectors, `embeddings.json`, sitemap and caches are rebuilt from the DB and carry a content hash. Drift is detected, never assumed away.
3. **Degrade gracefully, and say so.** Every fallback path sets a flag in the response (`intent_source`, `retrieval: vector|lexical|popularity`) and in metrics, logged once at startup rather than on every request.
4. **Preferences rank, they don't exclude.** Format, category and emotion are boosts. Hard filters are only for safety (NSFW, moderation status).
5. **Cold start is a budget.** Serverless functions must not load 400 MB of models per cold start.

### 8.2 The deployment decision (G5): choose one

| | **Option A: split hosting (recommended)** | **Option B: all-Vercel, model-free at query time** |
|---|---|---|
| Frontends | Vercel (SPA + Next.js) | Vercel |
| API | Container on Railway/Render/Fly (existing `Dockerfile`, 1 worker, MiniLM + emotion resident, about 1 GB RAM) | Vercel Python function |
| Query embedding | Local MiniLM (16 ms warm) | Hosted embedding API (adds a vendor and per-call cost), **or** opt in to large functions (`VERCEL_SUPPORT_LARGE_FUNCTIONS=1`, up to 5 GB, beta) and accept multi-second cold starts |
| Vectors | Precomputed; NumPy in-process at ≤50k, Qdrant Cloud beyond | Precomputed in Postgres (pgvector) or loaded from a JSON/NPY artifact |
| Emotion | Local DistilRoBERTa | Drop it or use an LLM call; use the rule fallback |
| Pros | Code already works this way; fastest warm latency; $0–5/mo | One platform, one deploy |
| Cons | Two platforms, CORS between them | Re-architects the AI path; vendor cost per query; quality risk |

**Recommendation:** Option A. It matches the code you already wrote, keeps the AI in the product, and keeps Vercel for what it is best at here (static and SSR frontends). Keep the `api/index.py` work as a **degraded preview** path, but don't present it as the product.

### 8.3 Target runtime (Option A)

```mermaid
flowchart LR
  U[Users] --> V[Vercel<br/>SPA + Next.js SSG/ISR]
  V -->|/api/* proxy rewrite| A[FastAPI container<br/>1 worker, models resident]
  A --> P[(Postgres<br/>Neon/Supabase)]
  A --> R[(Upstash Redis<br/>cache + rate limit)]
  A --> M[In-process vector matrix<br/>≤50k memes, hash-checked]
  A -. optional .-> G[Groq intent]
  V --> C[R2 CDN<br/>thumbs/webp/gif/mp4]
  J[Scheduled jobs<br/>trending hourly · popularity daily · retention daily] --> A
  O[Offline pipeline<br/>collect→dedupe→OCR/BLIP/CLIP→embed→upload] --> P & C & M
```

### 8.4 Non-negotiable engineering rules
1. **Tests never touch developer or production state.** All file paths (SQLite, Qdrant, caches) come from `tmp_path` fixtures.
2. **No hardcoded success.** No `"verified": True` literals. A status is computed, or it is `"UNVERIFIABLE"`.
3. **Every documented number has a test.** Meme count, workers, coverage and deployed URLs get assertions in `tests/test_docs_truthfulness.py`.
4. **Production fails fast.** If a required env var is missing in `APP_ENV=production`, the app refuses to boot. Dev keeps the fallbacks.
5. **Relevance is gated in CI.** `evaluate.py` runs on the golden set; a P@5 or MRR drop of more than 0.05 fails the PR.
6. **Diversity and dedupe in every result list.** No two results with the same canonical meme; a minimum of distinct results across the golden set.
7. **One source of truth per concern:** DB for memes, `project-vision/` for intent, this report for status, `.planning/` for active work.
8. **Pin dependencies** and keep one lockfile per runtime.
9. **Docs-serving endpoints are off in production.**
10. **Definition of done** (from `project-vision/README-INDEX.md`): pytest + vitest + both builds green, manual smoke of search → preview → copy/download/share → vote → favorites → trending → admin, no secrets, docs updated.

---

## 9. Roadmap to close the gaps

| Phase | Goal | Gaps | Exit criteria (all must be measured) | Effort |
|---|---|---|---|---|
| **1. Make search right** | Core feature works by default | G1, G2, G3 (dedupe only), G10 (flaky test) | 10 golden queries give ≥15 distinct memes; *This Is Fine* and *Surprised Pikachu* rank top-1 for their queries; index count = DB count; full pytest green twice in a row | 1.5 d |
| **2. Decide and deploy** | Real URLs | G4, G5, G13, G14 | Preview URL live; `/health` from outside shows `retrieval: vector`; Sentry receives a test event; Redis `cached:true` on the 2nd call | 2 d |
| **3. Own the data** | Corpus and media you control | G3 (volume), G7, G8 | ≥1,000 deduped memes; 100 % R2-served with WebP thumbs; image vectors populated or removed | 3–4 d |
| **4. Prove quality** | Measured relevance | G9, G10 | Eval in CI; documented P@5/MRR with and without Groq; Playwright smoke green | 2 d |
| **5. Slim and truthful** | Smaller, honest codebase | G6, G11, G12, G15, G16 | `DOCS_ENABLED=false` in prod; 0 hardcoded attestations; README rewritten; 3 CI workflows; lockfiles | 2–3 d |
| **6. Growth surfaces** | SEO and mobile | G17, G18 | Sitemap lists every meme; Rich Results pass; EAS preview build installs | 2–3 d |

**Total to a launchable v1:** about 12–15 focused solo days, plus collection and store-review waits.

---

## 11. Remediation applied on 2026-12-17 (same day)

| Gap | Change | Evidence |
|---|---|---|
| **G1** GIF filter collapsed search | Default format is `any` everywhere (`search.py`, `models/search.py`, Vite store/hooks/ChatTab/api, Next `lib/api.ts`). `recommend()` retrieves across all formats and unions preferred-format hits; rerank applies the format boost | New `tests/test_search_relevance_regressions.py`: 5 situation queries map to 5 distinct correct memes, including with `format_preference: "gif"` |
| **G2** Tests overwrote the dev Qdrant index | `conftest.py` sets `QDRANT_LOCAL_PATH=""`, `QDRANT_URL=""` before import | Regression test asserts no on-disk client in tests. Rebuild your local index once: `python scripts/index_to_qdrant.py --recreate --skip-images` |
| **G5** Vercel served keyword-only search | MiniLM exported to int8 per-channel ONNX (`backend/models/minilm-onnx`, 23 MB, 0.992 agreement), `onnx_encoder.py`, ONNX fallback in `embedding_service`, loaded at Vercel cold start; corpus vectors precomputed (`build_corpus_vectors.py`, 212 kB, hash- and model-checked) | Clean venv with **only** root `requirements.txt` + `VERCEL=1` via `api/index.py`: health `embeddingBackend: onnx`, `retrieval: semantic`, 145 memes auto-seeded, all core routes 200 |
| Duplicates in results | `_deduplicate` collapses name variants (token-subset rule) | Unit test |
| Emotion always "relatable" | Endpoint reads `result["emotion"]["primary"]` | Unit test |
| `limit > 5` silently capped | `rerank(..., limit=max(limit, 5))` | Unit test |
| ~1 s per search on live-media HTTPS | Meme-API cached per subreddit; shared thread pool with a real 0.8 s budget; Giphy only when a key is set | Warm Vercel-runtime searches ~100 ms (were ~1,000 ms) |
| Per-request ERROR log spam | "qdrant-client not installed" logged once at INFO | — |
| Pure-Python cosine | NumPy `_batch_cosine` in the in-process path | Unit test vs. scalar cosine |
| Next.js pre-rendered **0** meme pages | `generateStaticParams` read `memes/results`, but the API returns `items` | `next build` produced **166 static pages** (145 `/meme/[slug]`) |
| Next.js prod API routing | `/api/v1/*` rewrite to `NEXT_PUBLIC_API_URL`; removed no-op self-rewrite | — |
| Version drift | `APP_VERSION` defaults to 2.0.0 and FastAPI uses it | — |
| Duplicate CI (G12) | Removed `ci_cd.yml` and `test.yml`. `ci.yml`, `deploy.yml`, `cron.yml` kept (the attestation code reads them) | — |
| Docs (G11) | README rewritten as a product README | — |

**Still open (need accounts, keys or curation, not code):** G3 corpus volume (145 memes, with no flight/study/crush/promotion memes, which is why those queries rank loosely), G4 actual deployment and env vars, persistent `DATABASE_URL` on Vercel, G6 docs-serving routes, G7 own CDN, G8 image vectors, G9 Groq key, G14 Sentry, G17 mobile store build. Prisma and `railway.toml` are kept because tests and attestation code read them.

---

## 10. Reproduce this report

```powershell
# tests and builds
cd D:\memegpt\backend; python -m pytest tests -q
cd D:\memegpt\frontend; npx vitest run; npx tsc --noEmit; npx vite build
cd D:\memegpt\apps\web; npx tsc --noEmit

# corpus and index truth
cd D:\memegpt\backend
python -c "import sqlite3;c=sqlite3.connect('memegpt.db');print(c.execute('select count(*), sum(gif_url is not null and gif_url!=\"\"), sum(indexed_at is not null) from memes').fetchone())"
python -c "from qdrant_client import QdrantClient as Q;c=Q(path='qdrant_storage');print(c.get_collection('memes').points_count)"

# G1 regression probe: should NOT return the same memes for every query
python -c "from fastapi.testclient import TestClient as T;from app.main import app;c=T(app);[print(q,[r['name'] for r in c.post('/api/v1/search',json={'query':q,'limit':3}).json()['results']]) for q in ['the server is on fire but I am calm','surprised by an obvious outcome']]"
```

*Where this report and any older checklist disagree, this report wins until it is re-scored. Every number above was read from code, data, a test run or an HTTP probe on 2026-12-17.*
