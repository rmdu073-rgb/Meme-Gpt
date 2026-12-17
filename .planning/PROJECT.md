# MemeGPT — Vercel Full-Stack Deployment & Visual Integrity

## What This Is
MemeGPT is an AI-powered conversational meme recommendation and catalog platform consisting of:
- **Backend (`backend/`)**: FastAPI REST + semantic search API (`app.main:app`) with SQLAlchemy (PostgreSQL / SQLite), precomputed embeddings, Groq/rule intent parsing, JWT/OAuth auth, collections, trending, and moderation.
- **Primary Frontend (`frontend/`)**: React 19 + Vite SPA with interactive 3D canvas background, conversational AI matcher, meme browser, trending feed, saved collections, analytics, admin panel, and marketing landing page (`/landing.html`).
- **SEO Web App (`apps/web/`)**: Next.js 14 marketing & programmatic SEO site.

## Core Goal
Make the entire project — both backend and frontend — genuinely deploy-ready on Vercel (single-project unified deployment at repo root AND standalone frontend/web builds), ensuring every view, meme image, GIF, route, and API endpoint renders visibly and cleanly without broken images, dead links, read-only filesystem crashes, or bundle-size failures.

## Methodology
Planned and tracked via **GSD** (`.planning/`) and verified via **GRAVITAS** (grounded read-before-write, scoped edits, executable verification evidence, no unverified claims).
