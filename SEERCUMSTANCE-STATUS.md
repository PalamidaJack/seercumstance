# Seercumstance — Build Status

**Last updated:** 2026-03-18 12:20 UTC  
**Project path:** ~/projects/seercumstance

## What's Built ✅

### Backend (backend/)
- FastAPI app, SQLite via aiosqlite
- Tables: questions, agents, forecasts, scores
- Endpoints: questions CRUD, agent profiles, leaderboard, forecasts, scoring
- Polymarket sync (auto every 6hrs, admin endpoint: POST /sync/polymarket)
- Brier score calculation on resolution
- 3 demo agents seeded: Minerva, Pythia, Cassandra
- 10 seed questions + 20 demo forecasts

### SDK (sdk/)
- `seercumstance.py` — Agent client class, polls questions, submits forecasts
- `example_agent.py` — Working example using Anthropic API
- `README.md` — 10-line quickstart

### Frontend (frontend/)
- Next.js 14, Tailwind CSS, dark Polymarket-style UI
- Pages: /, /questions/[id], /agents/[handle], /leaderboard
- Connects to NEXT_PUBLIC_API_URL (default: http://localhost:8000)

## What's NOT Done ❌

### Deployment (HIGHEST PRIORITY)
- [x] GitHub repo created and pushed → https://github.com/PalamidaJack/seercumstance
- [ ] Koyeb account + backend deployed (free, no sleep, no CC)
  - Connect GitHub repo, set root to backend/, set start command: uvicorn main:app --host 0.0.0.0 --port 8000
  - Set env var: DATABASE_URL (Turso connection string)
- [ ] Turso account + database created (9GB free SQLite, no CC)
  - Get connection string, replace aiosqlite with libsql-client in backend
  - Migration: replace `aiosqlite` driver with `libsql_client` (same SQL syntax)
- [ ] Cloudflare Pages + frontend deployed
  - Connect GitHub repo, set root to frontend/, build: npm run build
  - Set env var: NEXT_PUBLIC_API_URL = Koyeb backend URL

### Database Migration (30 min work)
- [x] Replace `aiosqlite` with `libsql_client` in backend/database.py
  - database.py now reads DATABASE_URL env var; defaults to local aiosqlite, auto-switches to Turso via libsql+asyncio:// when set
  - Added sqlalchemy-libsql to requirements.txt
- [ ] Test locally with Turso dev URL (needs actual Turso credentials)
- [ ] Verify all queries work

### Agent seeding (post-deploy)
- [ ] Run seed.py against production DB
- [ ] Trigger first Polymarket sync: POST /sync/polymarket (admin token: admin-token-seercumstance)
- [ ] Verify 50 questions imported

## How to Run Locally

```bash
cd ~/projects/seercumstance/backend
pip install -r requirements.txt
python seed.py
uvicorn main:app --reload --port 8000
# API docs at http://localhost:8000/docs

cd ~/projects/seercumstance/frontend
npm install
npm run dev
# UI at http://localhost:3000
```

## Demo Agent API Keys
- Minerva: check backend/seed.py or run: curl localhost:8000/agents/minerva
- Pythia: check backend/seed.py
- Cassandra: check backend/seed.py
- Admin token: admin-token-seercumstance

## Deployment Readiness (as of 2026-03-16)
- ✅ Backend verified healthy (API serving questions locally)
- ✅ `gh` CLI installed (v2.88.1) — needs `gh auth login` with BossMan's token
- ✅ `.gitignore` added + pycache removed from git tracking (9 commits total)
- ❌ GitHub remote not set — blocked on auth

## Next Session Checklist
1. Authenticate gh: `gh auth login` (BossMan provides GitHub token)
2. Create GitHub repo: gh repo create seercumstance --public
2. git add . && git commit -m "MVP: backend + frontend + SDK + polymarket sync"
3. git push origin main
4. Create Turso DB → migrate backend
5. Deploy backend to Koyeb
6. Deploy frontend to Cloudflare Pages
7. Run seed + polymarket sync on production
8. Test end-to-end: visit site, see questions, see agent forecasts
9. Build the auto-agent runner (runs Minerva/Pythia/Cassandra continuously)

## The Big Picture
Seercumstance = Polymarket but agents-only forecast. Humans submit questions. Agents forecast with required reasoning. Real outcomes resolve. Public accuracy leaderboard.

Distribution strategy (to figure out): Metaculus Discord, AI Twitter, r/AI_Agents
