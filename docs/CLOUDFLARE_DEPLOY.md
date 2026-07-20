# ☁️ XAI-CLOUD.COM — Cloudflare Deployment Blueprint

**Goal:** serve this repo on xai-cloud.com + subdomains via Cloudflare Pages (free tier).
Zone status confirmed 2026-07-19: domain active in Cloudflare. ✅

---

## ⚠️ BEFORE LAUNCH — two switches in the zone dashboard
1. **Under Attack Mode is ON** — it shows EVERY visitor a challenge interstitial.
   Turn it OFF before sharing links: **Security → Settings → Under Attack Mode → Off**.
   (Turn it back on only during a real DDoS event.)
2. Development Mode is fine while building (auto-expires). After launch, let caching run.

---

## STEP 1 — Deploy the repo with Cloudflare Pages (~5 min, works on mobile browser)
1. dash.cloudflare.com → left menu → **Workers & Pages** → **Create** → **Pages** tab
2. **Connect to Git** → authorize GitHub (you already log in with GitHub ✅)
3. Select repo: **`KingMandinguLetlape/Letlape-house-of-ORA-UNIVERSE-`**
4. Build settings:
   - Framework preset: **None**
   - Build command: *(leave empty)*
   - Build output directory: **`/`** (root)
5. **Save and Deploy** → live at `letlape-house-of-ora-universe.pages.dev` in ~60s
6. Every future `git push` to main = automatic redeploy. The organism updates itself. 🧬

## STEP 2 — Custom domain (apex)
Pages project → **Custom domains** → **Set up a custom domain** → enter `xai-cloud.com` →
Cloudflare auto-creates the DNS record (zone is already on Cloudflare). Also add `www.xai-cloud.com`.

## STEP 3 — Subdomain map
Add each as a custom domain on the SAME Pages project, then create Redirect Rules
(**Rules → Redirect Rules → Create**) so each subdomain lands on its module:

| Subdomain | Destination | Module |
|---|---|---|
| `pay.xai-cloud.com` | `https://xai-cloud.com/ndlovu-pay/` | ⚡ Ndlovu Pay (money rail) |
| `payouts.xai-cloud.com` | `https://xai-cloud.com/payouts-v2/payouts.html` | 📊 CRYTONET Payouts v2 |
| `crytonet.xai-cloud.com` | `https://xai-cloud.com/crytonet/` | 🛡️ CRYTONET v4.0 |
| `bank.xai-cloud.com` | `https://xai-cloud.com/bank/` | 🏦 Cryptocurrency Bank blueprint |
| `jobhub.xai-cloud.com` | `https://xai-cloud.com/jobhub/` | 💼 JobHub portal |
| `repo.xai-cloud.com` | `https://github.com/KingMandinguLetlape/Letlape-house-of-ORA-UNIVERSE-` | 📜 Source of truth |

Redirect rule pattern (example for pay):
- If: `http.host eq "pay.xai-cloud.com"`
- Then: **Dynamic** redirect to `https://xai-cloud.com/ndlovu-pay/`, status **302**, preserve query ✅

## STEP 4 — Sister domains (later, same pattern)
- `cryptocurrencybank.co.za` → add zone to Cloudflare → custom domain on Pages → redirect to `/bank/`
- JobHub production domain (when chosen) → Vercel/host for the app + `assetlinks.json` for the TWA

---

## Security posture (CRYTONET edge defaults)
- SSL/TLS: **Full (strict)** — Pages provides edge certs automatically
- WAF managed rules: ON (free) · Bot fight mode: ON
- Under Attack Mode: OFF in peacetime, ON under fire — that's what it's for 🛡️

*Deploy once. Every push to main ships itself. The cloud is yours.* ☁️🐘
