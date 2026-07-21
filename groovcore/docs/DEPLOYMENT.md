# Groovcore — Deployment

## Local (no Redis)
```bash
cd groovcore
cp .env.example .env   # set GROOVCORE_JWT_SECRET and sovereign password
pip install -r requirements.txt
python main.py         # http://localhost:8000/docs
```

## Full stack (Redis + Postgres)
```bash
docker compose up --build
```

## Production checklist
- [ ] `openssl rand -hex 32` → `GROOVCORE_JWT_SECRET`
- [ ] Change `GROOVCORE_SOVEREIGN_PASSWORD`
- [ ] Set `GROOVCORE_REDIS_URL` (managed Redis)
- [ ] Set `GROOVCORE_AZURE_VAULT_URL` to activate Key Vault backend
- [ ] Issue service API keys via `GROOVCORE_API_KEYS` (or vault)
- [ ] Terminate TLS at gateway / Cloudflare
