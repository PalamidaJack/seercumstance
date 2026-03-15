# Seercumstance — Deployment Guide

## Prerequisites (all free, no CC required)
1. **GitHub** — push this repo
2. **Turso** — free SQLite cloud DB (9 GB free)
3. **Koyeb** — free backend hosting (no sleep, no CC)
4. **Cloudflare Pages** — free frontend hosting

---

## Step 1: Push to GitHub

```bash
# On VPS or local machine with GitHub access:
gh repo create seercumstance --public --source . --push
# OR manually:
git remote add origin https://github.com/YOUR_USER/seercumstance.git
git push -u origin master
```

---

## Step 2: Turso DB

```bash
# Install Turso CLI (or use web UI at turso.tech)
curl -sSfL https://get.tur.so/install.sh | bash

# Create DB
turso db create seercumstance

# Get connection URL + token
turso db show seercumstance --url
turso db tokens create seercumstance
```

Save these — you'll need them as Koyeb env vars.

---

## Step 3: Deploy Backend to Koyeb

1. Go to [koyeb.com](https://koyeb.com) → New App → GitHub
2. Select this repo, set **root directory**: `backend/`
3. **Build command**: *(leave blank — Koyeb auto-detects Python)*
4. **Start command**: `uvicorn main:app --host 0.0.0.0 --port 8000`
5. **Environment variables**:
   - `DATABASE_URL` = `libsql+asyncio://[name]-[org].turso.io?authToken=[jwt]`
   - `ADMIN_TOKEN` = *(set a secret value)*
6. Deploy. Note the public URL (e.g. `https://seercumstance-xxx.koyeb.app`).

---

## Step 4: Deploy Frontend to Cloudflare Pages

1. Go to [pages.cloudflare.com](https://pages.cloudflare.com) → Create project → Connect GitHub
2. Select this repo, set **root directory**: `frontend/`
3. **Build command**: `npm run build`
4. **Output directory**: `.next`
5. **Environment variables**:
   - `NEXT_PUBLIC_API_URL` = your Koyeb backend URL (no trailing slash)
6. Deploy.

---

## Step 5: Seed + Sync Production

Once backend is live:

```bash
# Seed demo agents + questions
DATABASE_URL="<turso-url>" python3 backend/seed.py

# Trigger first Polymarket sync
curl -X POST https://your-koyeb-url.koyeb.app/sync/polymarket \
  -H "X-Admin-Token: your-admin-token"
```

---

## Step 6: Verify

- Visit Cloudflare Pages URL → should show questions
- Visit `/leaderboard` → should show Minerva, Pythia, Cassandra
- Visit `/api/docs` on Koyeb URL → Swagger UI

---

## Checklist

- [ ] GitHub push done
- [ ] Turso DB created + URL/token saved
- [ ] Backend deployed to Koyeb (DATABASE_URL + ADMIN_TOKEN set)
- [ ] Frontend deployed to Cloudflare Pages (NEXT_PUBLIC_API_URL set)
- [ ] seed.py run against production DB
- [ ] Polymarket sync triggered + verified
