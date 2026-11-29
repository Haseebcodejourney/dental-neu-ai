# Contabo deploy notes — Dental NEU AI

Date: 2026-11-29 ~16:42 Asia/Nicosia (live-deploy request)
Status: **BLOCKED on SSH** — cannot install FE/BE until Contabo accepts our key or password.
Repo: `C:\Users\micro\dental-neu-ai` → https://github.com/Haseebcodejourney/dental-neu-ai
PR: https://github.com/Haseebcodejourney/dental-neu-ai/pull/11 (`cursor/contabo-deploy-6752`)
Task: UP-21 Contabo FE+BE deploy and push
MOPG train: complete separately; local `dental-yolo.pt` promoted (not required for FE+BE go-live).

## Verdict

Wanted: live Nest + Next on Contabo. **Not live yet.**  
`13.140.160.31:22` is up but every SSH auth attempt fails. Without SSH we cannot install Docker or start the stack.

| Probe (2026-11-29) | Result |
| --- | --- |
| TCP 22 | Open |
| TCP 80 | Open — HTTP **404** (not our app; something else / empty default) |
| TCP 3000 / 3041 | Timeout (not published) |
| Deploy key `cursor-agent-contabo-deploy` | AuthenticationException |
| Password previously shared | AuthenticationException (not re-printed here) |
| Other local keys | AuthenticationException |

## Hamza — do this now (then say “retry SSH”)

1. Contabo panel → VPS **vmi3786753** → SSH keys  
2. Add / replace key with **exactly** this public key (name e.g. `cursor-agent-deploy`):

```text
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAICu7GbskzgFdeu2IajCPx4N9Wf7cZZefzrZNyX3e6qca cursor-agent-contabo-deploy
```

Fingerprint on this PC: `SHA256:XYoSmxtxPdKg1hjVem8R+gL/WdRItnxL3lq1fMIGg00`  
Private key already at: `C:\Users\micro\.ssh\cursor-agent-contabo-deploy` (never paste private key into chat)

3. Click **Reset credentials** once  
4. Wait **1–2 minutes**  
5. Firewall: allow **TCP 22** and **TCP 80**  
6. Reply here — we will SSH and run the compose deploy immediately

**Alternate:** Contabo **VNC / browser console** → login as root → append the same pubkey line to `/root/.ssh/authorized_keys` → save → tell us to retry (no Reset credentials needed if authorized_keys is edited live).

**Alternate password:** After Reset credentials, send the **exact** new root password (do not invent). Prior password was rejected.

## After SSH works (we run this)

```bash
curl -fsSL https://get.docker.com | sh
git clone https://github.com/Haseebcodejourney/dental-neu-ai.git /opt/dental-neu-ai
cd /opt/dental-neu-ai
git fetch origin cursor/contabo-deploy-6752 && git checkout cursor/contabo-deploy-6752
# or merge PR #11 to main first
cp deploy/.env.prod.example deploy/.env.prod
# set POSTGRES_PASSWORD + CORS_ORIGINS=http://13.140.160.31
docker compose -f deploy/docker-compose.prod.yml --env-file deploy/.env.prod up -d --build
```

Planned live URLs:

- UI: http://13.140.160.31/
- API health: http://13.140.160.31/api/health
- DB health: http://13.140.160.31/api/health?db=true

Optional later: `--profile ml` + copy `dental-yolo.pt` (not in git).

## Ready on this PC

- Deploy Dockerfiles + compose + nginx in PR #11
- mopg7 weights local at `ml-service/models/dental-yolo.pt`
- No secrets in git
