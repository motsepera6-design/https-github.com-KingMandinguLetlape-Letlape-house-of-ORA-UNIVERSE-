# ☁️ XAI-Cloud — Automated Setup

**`xai-cloud-setup.sh`** — one script configures the entire zone via the Cloudflare API:
zone hardening (18 settings), 8 DNS records, 6 subdomain redirect rules. Idempotent.

## Run order
1. **Deploy Pages first** (dashboard, 5 clicks — see `docs/CLOUDFLARE_DEPLOY.md` Step 1).
   Note your Pages domain, e.g. `letlape-house-of-ora-universe.pages.dev`.
2. **Create a scoped API token** (dash.cloudflare.com → My Profile → API Tokens):
   - Permissions: `Zone → DNS → Edit` + `Zone → Zone Settings → Edit`
   - Zone Resources: `Include → Specific zone → xai-cloud.com`
3. **Run:**
   ```bash
   export CF_API_TOKEN="<scoped-token>"
   export PAGES_DOMAIN="<your-project>.pages.dev"
   bash xai-cloud-setup.sh
   ```
   (Any terminal works — Replit Shell, Termux on Android, a PC, or GitHub Actions.)
4. **Delete the token** after the run. Never commit it, never share it.

## What gets configured
| Layer | Result |
|---|---|
| Security | Under Attack Mode OFF (peacetime), HTTPS forced, TLS ≥1.2 + 1.3, HSTS 1yr incl. subdomains, browser check, hotlink protection |
| Speed | Brotli, HTTP/3, Early Hints, IPv6, caching ON (launch mode) |
| DNS | apex + www + pay/payouts/crytonet/bank/jobhub/repo → Pages (proxied) |
| Redirects | each subdomain → its module (see `docs/CLOUDFLARE_DEPLOY.md` map) |

After the Pages custom domain shows **Active**, upgrade SSL `full` → `strict`
(one command, printed at the end of the script).
