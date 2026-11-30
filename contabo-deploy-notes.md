# Contabo deploy notes — Dental NEU AI

Date: 2026-11-29 ~19:30 Asia/Nicosia  
Status: **LIVE** — Nest backend + Next frontend on Contabo  
Repo: `C:\Users\micro\dental-neu-ai` → https://github.com/Haseebcodejourney/dental-neu-ai  
PR: https://github.com/Haseebcodejourney/dental-neu-ai/pull/11 (`cursor/contabo-deploy-6752`)  
Task: UP-21 Contabo FE+BE deploy and push

## Live URLs

| URL | Check (2026-11-29 Asia/Nicosia) |
| --- | --- |
| http://13.140.160.31/ | **200** — Diagnose UI |
| http://13.140.160.31/api/health | **200** `{"status":"ok",...}` |
| http://13.140.160.31/api/health?db=true | **200** `database.status=up` |

## How it is deployed (shared VPS)

Host **vmi3786753** already runs HawkBytes/HawkLens/etc. via host nginx on `:80`/`:443`.

- Code: `/opt/dental-neu-ai` (branch `cursor/contabo-deploy-6752`)
- Compose: `deploy/docker-compose.prod.yml` + `deploy/docker-compose.contabo-shared.yml`
- Containers: `deploy-frontend-1` → `127.0.0.1:3050`, `deploy-backend-1` → `127.0.0.1:3051`, `deploy-postgres-1` (internal)
- Host nginx site: `/etc/nginx/sites-available/dental-neu-ai-ip` (`server_name 13.140.160.31`)
- Secrets: `/opt/dental-neu-ai/deploy/.env.prod` (chmod 600, **not** in git)
- SSH: `IdentityFile C:\Users\micro\.ssh\cursor-agent-contabo-deploy` → `root@13.140.160.31`

ml-service / YOLO `.pt` **not** deployed on Contabo yet (optional `--profile ml`).

## Ops

```bash
cd /opt/dental-neu-ai
docker compose -f deploy/docker-compose.prod.yml -f deploy/docker-compose.contabo-shared.yml --env-file deploy/.env.prod ps
docker compose -f deploy/docker-compose.prod.yml -f deploy/docker-compose.contabo-shared.yml --env-file deploy/.env.prod logs -f backend
```

Other domains on this VPS remain on their nginx sites; unknown Host still 404 via catchall.
