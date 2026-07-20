#!/usr/bin/env bash
# ════════════════════════════════════════════════════════════════════════════
# XAI-CLOUD.COM — ONE-SHOT CLOUDFLARE EMPIRE SETUP
# CRYTONET edge doctrine · Mandingu Network v3.0 · Letlape Holdings
#
# What this does (idempotent — safe to run multiple times):
#   1. Resolves the zone ID for xai-cloud.com
#   2. Hardens zone settings (CRYTONET edge posture, kills Under Attack Mode)
#   3. Creates all DNS records (apex + www + 6 subdomains → Cloudflare Pages)
#   4. Installs subdomain redirect rules (each subdomain → its module)
#
# USAGE:
#   export CF_API_TOKEN="your-scoped-token"     # Zone.DNS Edit + Zone.Settings Edit
#   export PAGES_DOMAIN="your-project.pages.dev" # after Pages deploy (Step 1 in blueprint)
#   bash xai-cloud-setup.sh
#
# Get a SCOPED token: dash.cloudflare.com → My Profile → API Tokens → Create Token
#   Permissions: Zone → DNS → Edit  |  Zone → Zone Settings → Edit
#   Zone Resources: Include → Specific zone → xai-cloud.com
#   Delete the token after running. Never commit it. Never share it.
# ════════════════════════════════════════════════════════════════════════════
set -euo pipefail

ZONE_NAME="xai-cloud.com"
API="https://api.cloudflare.com/client/v4"

: "${CF_API_TOKEN:?Set CF_API_TOKEN first (scoped token — see header)}"
: "${PAGES_DOMAIN:?Set PAGES_DOMAIN (your Cloudflare Pages domain, e.g. ora-universe.pages.dev)}"

AUTH=(-H "Authorization: Bearer ${CF_API_TOKEN}" -H "Content-Type: application/json")

say()  { printf "\n\033[1;36m⚡ %s\033[0m\n" "$*"; }
ok()   { printf "  \033[1;32m✔ %s\033[0m\n" "$*"; }
warn() { printf "  \033[1;33m⚠ %s\033[0m\n" "$*"; }
die()  { printf "\033[1;31m✖ %s\033[0m\n" "$*" >&2; exit 1; }

# ── 1. Resolve zone ─────────────────────────────────────────────────────────
say "Resolving zone: ${ZONE_NAME}"
ZONE_RESP=$(curl -fsS "${AUTH[@]}" "${API}/zones?name=${ZONE_NAME}")
ZONE_ID=$(echo "$ZONE_RESP" | grep -o '"id":"[a-f0-9]*"' | head -1 | cut -d'"' -f4)
[ -n "$ZONE_ID" ] || die "Zone not found or token lacks access: $ZONE_RESP"
ok "Zone ID: $ZONE_ID"

# ── 2. Zone settings — CRYTONET edge posture ────────────────────────────────
set_setting() { # id, json-value
  local id="$1" val="$2"
  local r
  r=$(curl -fsS -X PATCH "${AUTH[@]}" "${API}/zones/${ZONE_ID}/settings/${id}" \
        -d "{\"value\":${val}}" || true)
  if echo "$r" | grep -q '"success":true'; then ok "setting ${id} → ${val}";
  else warn "setting ${id} — API said: $(echo "$r" | head -c 200)"; fi
}

say "Hardening zone settings (peacetime posture)"
set_setting security_level            '"medium"'   # Under Attack Mode OFF — visitors pass clean
set_setting always_use_https          '"on"'
set_setting automatic_https_rewrites  '"on"'
set_setting ssl                       '"full"'     # upgrade to "strict" once Pages custom domain is verified
set_setting min_tls_version           '"1.2"'
set_setting tls_1_3                   '"on"'
set_setting brotli                    '"on"'
set_setting early_hints               '"on"'
set_setting http3                     '"on"'
set_setting websockets                '"on"'
set_setting opportunistic_encryption  '"on"'
set_setting browser_check             '"on"'
set_setting email_obfuscation         '"on"'
set_setting hotlink_protection        '"on"'
set_setting ip_geolocation            '"on"'
set_setting ipv6                      '"on"'
set_setting development_mode          '"off"'      # launch mode — caching ON
set_setting security_header '{"strict_transport_security":{"enabled":true,"max_age":31536000,"include_subdomains":true,"nosniff":true}}'

# ── 3. DNS records — apex + www + 6 subdomains → Pages ─────────────────────
say "Installing DNS records → ${PAGES_DOMAIN}"
declare -a NAMES=("xai-cloud.com" "www" "pay" "payouts" "crytonet" "bank" "jobhub" "repo")

EXISTING=$(curl -fsS "${AUTH[@]}" "${API}/zones/${ZONE_ID}/dns_records?per_page=100" || echo '{}')

for n in "${NAMES[@]}"; do
  if echo "$EXISTING" | grep -q "\"name\":\"${n}.xai-cloud.com\""; then
    warn "DNS ${n} already exists — skipped"
    continue
  fi
  r=$(curl -fsS -X POST "${AUTH[@]}" "${API}/zones/${ZONE_ID}/dns_records" \
    -d "{\"type\":\"CNAME\",\"name\":\"${n}\",\"content\":\"${PAGES_DOMAIN}\",\"proxied\":true,\"ttl\":1}" || true)
  if echo "$r" | grep -q '"success":true'; then ok "DNS ${n}.xai-cloud.com → ${PAGES_DOMAIN} (proxied)";
  else warn "DNS ${n} — API said: $(echo "$r" | head -c 200)"; fi
done

# ── 4. Subdomain redirect rules — every subdomain → its module ──────────────
say "Installing subdomain redirect rules"
RULES=$(cat <<JSON
{
  "rules": [
    {
      "ref": "ora_pay",
      "expression": "(http.host eq \"pay.xai-cloud.com\")",
      "action": "redirect",
      "action_parameters": {"from_value": {"status_code": 302, "target_url": {"value": "https://xai-cloud.com/ndlovu-pay/"}, "preserve_query_string": true}},
      "enabled": true
    },
    {
      "ref": "ora_payouts",
      "expression": "(http.host eq \"payouts.xai-cloud.com\")",
      "action": "redirect",
      "action_parameters": {"from_value": {"status_code": 302, "target_url": {"value": "https://xai-cloud.com/payouts-v2/payouts.html"}, "preserve_query_string": true}},
      "enabled": true
    },
    {
      "ref": "ora_crytonet",
      "expression": "(http.host eq \"crytonet.xai-cloud.com\")",
      "action": "redirect",
      "action_parameters": {"from_value": {"status_code": 302, "target_url": {"value": "https://xai-cloud.com/crytonet/"}, "preserve_query_string": true}},
      "enabled": true
    },
    {
      "ref": "ora_bank",
      "expression": "(http.host eq \"bank.xai-cloud.com\")",
      "action": "redirect",
      "action_parameters": {"from_value": {"status_code": 302, "target_url": {"value": "https://xai-cloud.com/bank/"}, "preserve_query_string": true}},
      "enabled": true
    },
    {
      "ref": "ora_jobhub",
      "expression": "(http.host eq \"jobhub.xai-cloud.com\")",
      "action": "redirect",
      "action_parameters": {"from_value": {"status_code": 302, "target_url": {"value": "https://xai-cloud.com/jobhub/"}, "preserve_query_string": true}},
      "enabled": true
    },
    {
      "ref": "ora_repo",
      "expression": "(http.host eq \"repo.xai-cloud.com\")",
      "action": "redirect",
      "action_parameters": {"from_value": {"status_code": 302, "target_url": {"value": "https://github.com/KingMandinguLetlape/Letlape-house-of-ORA-UNIVERSE-"}, "preserve_query_string": false}},
      "enabled": true
    }
  ]
}
JSON
)

r=$(curl -fsS -X PUT "${AUTH[@]}" \
  "${API}/zones/${ZONE_ID}/rulesets/phases/http_request_dynamic_redirect/entrypoint" \
  -d "$RULES" || true)
if echo "$r" | grep -q '"success":true'; then ok "6 redirect rules installed";
else warn "redirect rules — API said: $(echo "$r" | head -c 300)"; fi

# ── Done ────────────────────────────────────────────────────────────────────
say "XAI-CLOUD EMPIRE CONFIGURED 🏛️"
cat <<EOF

  🌐 https://xai-cloud.com            → ORA Universe portal
  ⚡ https://pay.xai-cloud.com        → Ndlovu Pay
  📊 https://payouts.xai-cloud.com    → CRYTONET Payouts v2
  🛡️ https://crytonet.xai-cloud.com   → CRYTONET v4.0
  🏦 https://bank.xai-cloud.com       → Cryptocurrency Bank
  💼 https://jobhub.xai-cloud.com     → JobHub
  📜 https://repo.xai-cloud.com       → Source of truth

  Next: confirm the Pages custom domain is Active (Pages → Custom domains),
  then upgrade SSL to "strict":
    curl -X PATCH -H "Authorization: Bearer \$CF_API_TOKEN" \
      -H "Content-Type: application/json" \
      ${API}/zones/${ZONE_ID}/settings/ssl -d '{"value":"strict"}'

  Then DELETE the API token. Mission complete. 🐘
EOF
