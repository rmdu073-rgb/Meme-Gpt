# Roadmap

## Milestone 1: Vercel Full-Stack Deployment & Visual Integrity

### Phase 1: Vercel Deploy-Ready Architecture & Visual Integrity
**Goal:** Make both backend and frontend deploy-ready on Vercel with zero broken media, zero read-only FS or bundle-size failures, and verified end-to-end visibility.
**Requirements:** [VRC-01, VRC-02, VRC-03, VIS-01, VIS-02, VIS-03, VER-01]
**Status:** Complete (2026-12-17); see GAP-REPORT-2026-12-17.md section 11

Plans:
- [x] 01-01-PLAN.md — Vercel Serverless Python backend entrypoint, lean requirements, read-only FS / auto-seed / proxy / CORS hardening
- [x] 01-02-PLAN.md — Broken meme URL remediation (100% HTTP 200), CDN fallback fix, frontend same-origin API + resilient `<MemeMedia />` + `apps/web` Vercel alignment
- [x] 01-03-PLAN.md — Full Gravitas & GSD verification (backend pytest, frontend vitest/build, Next.js build, `api/index.py` Vercel cold-start simulation, 100% media URL probe)
