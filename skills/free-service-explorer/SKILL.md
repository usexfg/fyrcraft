---
name: free-service-explorer
description: Build a free-tier public explorer or stats app for a self-hosted service from one aggregate RPC snapshot. Use when the user wants a public dashboard, explorer, status page, or agent-facing stats app for a node, daemon, indexer, or API without paid hosting, fan-out RPC calls, or a build step.
version: "1.2.0"
---

# Free-Service Explorer

Build a public, zero-cost explorer for a service you run, from a single
aggregate snapshot instead of a fan-out of RPC calls.

```
app UI  ->  public HTTPS tunnel  ->  read-only bridge  ->  service RPC
```

## When to use

- "Make a public explorer / stats page / dashboard for my node."
- "I want a free dashboard for this daemon."
- "Expose these metrics to agents or users without giving them RPC access."

## Non-negotiables

1. **One aggregate call per load.** Add or reuse one summary endpoint that
   composes every group the page shows. Never one call per card.
2. **Cheap refresh.** Poll only a tip/health endpoint on a slow interval
   (60 s is fine). Re-pull the aggregate only when the tip advances.
3. **Read-only bridge.** The tunnel is public: allowlist exact paths
   (`/summary`, `/height`, `/info`, `/peers`) and return 403 for the rest.
   Never expose send/control/admin endpoints.
4. **Text-only source.** Keep the app to a few text files. If the runtime
   cannot store binary assets, inline images as chunked base64 data URIs.
5. **Self-contained styling.** Do not depend on the host shell's utility CSS.
6. **Exact-origin allowlists.** Server `fetch` needs the exact HTTPS origin;
   browser image/frame/connect sources are configured separately.

## Step 1: Design the aggregate

Group fields by the question an operator asks, not by source endpoint:

| Group | Answers |
|---|---|
| health | is it up, synced, reachable? |
| supply / value | how much exists, how much is locked, what is it worth? |
| price | what does the market say, in both directions? |
| epoch / progress | where are we in the current cycle? |
| assets / registry | what does the service hold or track? |
| recent activity | what happened lately? (last N blocks/events) |
| node info | version, height, peers, network |

Rules:

- **Additive only.** New fields must not change the meaning of old ones.
- **Both directions of every pair** (`a_per_b` and `b_per_a`), never rely on
  an ambiguously named ratio.
- **Units in the field name or comment** (atomics vs display, per-epoch vs
  per-year).
- **A valuation is not a supply.** Keep them in separate groups and say so.
- **Include a recent-activity array** (last 100 entries) in the same pull so
  the page needs no second endpoint.
- **Prove invariants**: e.g. `emitted + unminted == max_supply`, rewards match
  the node info, recent heights are descending and unique.

## Step 2: Build the page

- Lead with the one number that matters (hero), then the aggregate timeline,
  then supply/assets, then registry, then the block/event table.
- One card per concept. Never show the same stat in two cards.
- Show native units where the number *is* the price source; show a nominal
  unit only when it is explicitly a unit of account, and caveat it in italics
  ("not supply, not indicative of supply").
- Wide cards for the hero and timelines: `grid-column: 1 / -1`.
- `min-width: 0` on grid children, or a `white-space: nowrap` table forces the
  whole page wider than the viewport.
- Scroll wrapper + sticky header for long tables.
- Rows: label left, value right, tabular numerals, dim reference for the
  original unit when you convert.
- Meaningful empty and error states; no vanity panels.
- Contrast: secondary text at 4.5:1 or better on the card surface.
- `:focus-visible` ring, `prefers-reduced-motion` disables transitions.

## Step 3: Publish and verify

1. Save with the expected revision (`If-Match`) and a fresh idempotency key.
2. Poll the build. Only `published` means live.
3. Verify **anonymously** (logged out), not just in your session:
   - call each op and confirm `ok: true` plus the expected fields;
   - probe the DOM: card order, row counts, `innerText`, image
     `naturalWidth`, computed widths;
   - `document.documentElement.scrollWidth == clientWidth`;
   - zero console errors;
   - screenshot the top and bottom.
4. If a check fails, fix and republish. Every publish is a new revision.

## Reference setup: Fuego full node + Charming app (runnable)

This is the exact stack this skill was distilled from. An agent with (a) a
synced Fuego full node (`fuegod`) with core RPC enabled and (b) the user's
Charming account credentials available can reproduce it end to end.
The canonical app sources live in the **usexfg/xfg-explorer** repo on
its **`stats` branch** (`charming/`, `cloudflare/`, `bridge/`) — clone
that, replace the `YOUR-TUNNEL-ORIGIN` / `YOUR-APP-URL` placeholders,
publish, verify. This skill keeps only the small generic templates
(`assets/charming-app/bridge.mjs`, `assets/cloudflare-worker.js`,
`assets/cloudflare-worker-project/`); do not copy the explorer back
into the skill or the daemon repo — duplicated copies drift (it
happened: the copies here and in fuego-suite diverged within days).

Architecture:

```
Charming app (public page)
  server.js  --fetch (allowlisted origin)-->  public HTTPS tunnel
  bridge.mjs (read-only allowlist)         -->  fuegod core RPC (localhost)
```

### 0. Prerequisites

- Synced `fuegod` with RPC bound (localhost is enough; the bridge proxies).
- Node.js 18+ for the bridge (no dependencies, plain `node:http`).
- A public HTTPS tunnel to the bridge port (ngrok free tier works; any
  equivalent HTTPS tunnel is fine). The tunnel hostname **will change**
  if it is a free/ephemeral one — when it does, update both placeholders
  below and republish.
- A Charming account. The publishing agent uses the user's own API token
  from their local config (ask the user where it lives; never print it,
  never commit it, never paste it into the app files).

### 1. Daemon fields the app consumes (all from ONE pull)

The app makes exactly one aggregate call per load, `get_network_summary`,
plus a cheap `getheight` tip check every 60 s (full pull only when the
height advances). Required groups in that response — if your node build
predates any group, build from a `fuego-suite` revision that includes it
(additive fields only; never change an existing field's meaning):

| Group | Fields the template uses |
|---|---|
| `heat` | `heat_supply`, `heat_on_deposit`, mint-rate num/denom |
| `amm` | `reserve_xfg`, `reserve_heat`, `spot_price`, `total_lp_shares`, `epoch_swap_fees`, `hearth_cd_share_pct` |
| `price` | `hearthstone`, `xfg_spot_usd`, `heat_per_xfg` **and** `xfg_per_heat` (both directions, always) |
| `tvl` | `amm_value_xfg`, `cd_locked_value_xfg`, `total_value_xfg`, `total_value_usd` |
| `xfg_supply` | `total_supply`, `circulating_supply` (emitted − Eternal Flame burns − legacy deposits), `max_supply`, `remaining_supply`, `last_block_reward` |
| `fci` | `index_cents` (par 100), `hearthstone_cents/usd`, six basket medians (power milli-USD/kWh; milk/bread/eggs/gas/rice cents), `completed_epochs`, `epochs_per_quarter`, `epoch_in_quarter`, `last_quorum_epochs` |
| `fee_pool_info` | `current_epoch_number`, `epoch_duration`, `current_epoch_swap_fees`, `fee_pool_balance`, `bonus_vault_balance`, `total_cd_locked`, `epoch_fee_rate`, `est_apy` |
| `public_audit` | `hearth_pool.protocol_lp_value_heat`, `treasury_accounts.{heat_reserve,pending_xfg}`, `swf_accounts.{vault_swf_heat,vault_swf_xfg}`, `eternal_flame_burn_total_xfg` |
| `recent_blocks` | last 100 entries, newest first (`height, hash, timestamp, tx_count, difficulty, cumul_size`) |
| `get_info` / `get_height` / `peer_list` / `fee_address` / `ethereal` / `all_aliases` | version, network, tx count, full-deposit amount, peers, EF total, alias registry |

Verify before building the page:

```bash
curl -s -X POST http://127.0.0.1:<daemon-rpc-port>/json_rpc \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":"0","method":"get_network_summary","params":{}}' \
  | python3 -c 'import sys,json; r=json.load(sys.stdin).get("result",{}); \
print(sorted(r.keys())); print("fci:", r.get("fci")); \
print("circulating:", (r.get("xfg_supply") or {}).get("circulating_supply"))'
```

(If your daemon exposes the method on a bridge path instead of
`/json_rpc`, run the same check against the bridge in step 2.)

Prove the invariants, don't just check presence:

- `total_supply + remaining_supply == max_supply`
- `circulating_supply == total_supply - ethereal_burned - legacy_deposits`
- `fci.hearthstone_usd` matches `price.hearthstone`
- `recent_blocks` heights descending and unique, newest = height − 1
- Launch invariant while the pool sits at seed: `heat_per_xfg == 0.125`,
  `xfg_per_heat == 8`

### 2. Read-only bridge (public tunnel front door)

Copy `assets/charming-app/bridge.mjs`. It forwards **only**
`/get_network_summary`, `/getheight`, `/getinfo`, `/peers` and serves a
status page at `/`; everything else gets 403. Never widen the allowlist
to send/control endpoints — the tunnel is public internet.

```bash
FUEGO_RPC_UPSTREAM=http://127.0.0.1:<daemon-rpc-port> \
CHARMING_APP_URL=https://<your-app-url> \
BRIDGE_PORT=<bridge-port> node bridge.mjs &
```

Note the bridge's own port vs the daemon port: the bridge listens on
`<bridge-port>`, the tunnel forwards to the bridge, and
`FUEGO_RPC_UPSTREAM` points at the daemon.

### 3. Public tunnel

```bash
ngrok http <bridge-port>   # or your tunnel equivalent
```

Copy the exact HTTPS origin it prints. That string is the only
per-install secret-shaped value in the app (it is public, but it is
*yours*): it goes in exactly two places in step 4.

### 4. App files

Clone the **usexfg/xfg-explorer** repo's `stats` branch (canonical
app sources) and replace `https://YOUR-TUNNEL-ORIGIN` with your tunnel
origin in **both**:

- `charming/package.json` → `charming.permissions.server.fetch`
- `charming/server.js` → `FUEGO_RPC_URL`

Rebrand if it is not a Fuego node page: `charming.name` in
`package.json`, the `<h1>` in `charming/ui.js` `frame()`, and the
card/row labels. Keep the structure: hero (TVL, left-aligned value) →
difficulty chart → epoch audit → supply (incl. circulating) → HEAT
collateral → Hearth Floor flanked by the two 0–8 spot meters → v12
pair (CDs + Aliases under one banner) → recent blocks table → block
activity chart (txn bars + block-time vs target) → Protocol Held with
composition bar → FCI full-width at the bottom (hearthstone first
row). `ui.js` embeds the emblem as a chunked base64 data URI because
the runtime stores text files only — swap that string if you rebrand
the logo. Syntax-check before every publish: `node --check ui.js`.
Publish from the explorer checkout, not from the daemon repo: the
daemon repo (fuego-suite) keeps only the `get_network_summary` fields
plus docs; frontends duplicated there drift within days.

### 5. Publish (Charming API)

```bash
# create the app once (returns the app id), then for every revision:
python3 -c "
import json
files={}
for f in ['package.json','server.js','ui.js','styles.css']:
    files[f]=open(f).read()
print(json.dumps({'files': files}))
" | curl -s -X PUT "https://charm.ing/app/<APP_ID>" \
  -H "Authorization: Bearer $(cat <your-token-file>)" \
  -H 'If-Match: W/"<current-revision>"' \
  -H "Idempotency-Key: deploy-<revision>-$(date +%s)" \
  -H 'Content-Type: application/json' --data-binary @-
```

Poll `GET https://charm.ing/api/v1/app-builds/<buildId>` until
`state == "published"` (only `published` is live). Every publish bumps
the revision; always send the current one in `If-Match` and a **fresh**
`Idempotency-Key`.

### 6. Verify anonymously, then hand over

Follow `references/verification.md`. Minimum bar before calling it done:
op-level field/invariant checks pass against the live summary, the
public page renders logged-out with the expected card order and row
values, `scrollWidth == clientWidth`, zero console errors, screenshots
of top and bottom. Then tell the user the three things that keep it
alive: the node must stay synced, the bridge process must keep running,
and a tunnel hostname change requires the two-placeholder edit in
step 4 plus a republish.

## Platform adapters beyond Charming

The pattern (one aggregate pull → read-only bridge → public tunnel →
polled page) is portable. What changes per host is only **where the
bridge lives** and **how the page reaches it**. Free-tier figures below
were verified against vendor pricing pages in Dec 2026; re-check before
quoting them to a user.

| Host | Free tier (verified) | Bridge placement | Page fetch path | Watch out |
|---|---|---|---|---|
| **Charming** (reference) | Free account; API-published revisions | Local `bridge.mjs` behind tunnel | Server-side `fetch`, exact-origin allowlist in `package.json` | Shell CSP `font-src` only self/charm.ing/fonts.gstatic.com; text-only files (embed images as data URIs) |
| **Cloudflare Workers + Pages** | Workers Free: 100k requests/day, 10 ms CPU/invocation; static asset requests free & unlimited | **Worker + static assets** (`assets/cloudflare-worker-project/`): same-origin `/api/*` allowlist proxy to the tunnel origin; `assets/cloudflare-worker.js` is the CORS variant for a separately hosted Pages origin | Browser → same-origin Worker `/api/...` → tunnel → local bridge or daemon. Subrequests from the Worker are not billed as requests | 10 ms CPU is plenty for a pass-through proxy, not for heavy transforms. Needs a Cloudflare account for a durable deploy; `wrangler deploy --temporary` is useful proof-only (claim/recreate promptly). Deploy via `wrangler deploy` or Git |
| **Vercel Hobby** | $0: 1M CDN requests/mo, 100 GB fast data transfer included | Serverless function / API route with the same allowlist | Browser → function → tunnel/daemon | Hobby function limits differ from Pro; check duration/concurrency quotas for your shape before committing |
| **Netlify Free** | $0 forever, **300 credits/mo metered** (deploy 15cr, requests 2cr/10k, bandwidth 20cr/GB, compute 10cr/GB-hour) | Netlify Function with the same allowlist | Browser → function → tunnel/daemon | Credit burn is the constraint: a 60 s tip poll per viewer is cheap, but a chatty page can eat the month. Private by default until published |
| **GitHub Pages** | Free static hosting from a repo (soft bandwidth/build limits apply) | **None hosted** — browser fetches the tunnel bridge directly | Browser → local `bridge.mjs` with `BRIDGE_CORS_ORIGIN=https://<owner>.github.io` (template includes the opt-in CORS mode) | No server fetch and no secrets: the tunnel origin sits in page source. That is fine for a read-only public bridge, never for anything authenticated |
| **Streamlit Community Cloud** | Free for public apps; deploy from a GitHub repo branch + file, push to update | None needed: the Streamlit app process fetches the bridge/tunnel server-side | Server-side (`requests`) → bridge; timer rerun for the tip check | Full Python rewrite of the UI (or embed the existing HTML via a custom component). Best if the operator already speaks Python |
| **Hugging Face Spaces** | CPU Basic hardware is free (2 vCPU/16 GB) **but creating new compute Spaces (Gradio/Docker) now requires a paid plan**; static Spaces are free | Static Space + CORS bridge, same as GitHub Pages | Browser → bridge | Do not plan a dynamic Space on the free tier anymore |

Sunsetting — do **not** build on: **Val Town** (shutdown announced
2027-01-10) despite a generous free tier, and **Deno Deploy** (sunset
announced for 2027-04). Check for a sunset banner before adopting any
platform in this space.

Selection guidance:

- Closest Charming parity (server-side fetch, no browser CORS, generous
  free quota, git/API deploys): **Cloudflare Workers + Pages**. The
  Worker replaces both the Charming server-fetch allowlist and, if you
  point it straight at the daemon through the tunnel, can replace the
  local bridge process entirely. The reference Fuego mirror was proven
  with the Worker+Assets template in `assets/cloudflare-worker-project/`
  (static page + same-origin `/api/*` allowlist); `wrangler deploy
  --temporary` works for a proof deployment, but a durable URL needs a
  claimed/real Cloudflare account.
- Zero new infrastructure: **GitHub Pages + CORS bridge**. Publish by
  pushing static files; the only moving parts stay on the operator's
  machine (daemon, bridge, tunnel).
- Already-in-Python shop: **Streamlit Community Cloud**.
- Vercel/Netlify work, but read their current function/credit quotas
  first — both meter differently from Charming/Cloudflare.

In every adapter the invariants from Steps 1–3 are unchanged: one
aggregate pull, additive fields, cheap tip polling, read-only
allowlisted bridge (never widen it for a new host), anonymous
verification after publish (now including a CORS preflight check on
browser-fetch adapters: an `OPTIONS` request must return your exact
origin, not `*` unless the data is fully public).

## Pitfalls from real builds

- A helper dropped during a rewrite throws only at render time. Run a syntax
  check and re-render after every rewrite.
- A version string from the node is not the app revision. Label it
  (`node vX.Y.Z`) or users will ask why it does not match.
- A nominal-unit figure that duplicates another row means the conversion was
  pointless. Keep native units when both sides of a pool are shown.
- Stale comments lie. Check the code that actually assigns the value before
  labelling its unit.
- Before recreating a deleted asset, check git history:
  `git show <delete-commit>^:path/to/asset`.
- Middle-dot chains, em dashes, and generic purple gradients are AI tells.
  Prefer spacing, periods, and one deliberate accent.
- Do not trust a green build alone: restart the service on the rebuilt binary
  and confirm the new fields are actually served.
- Host-shell CSP governs the iframe: check the console after adding any
  external-ish resource. On Charming, `font-src` allows only self
  (charm.ing) and fonts.gstatic.com — embedded `data:` fonts are blocked,
  so a display font must come from Google Fonts, a local install match in
  the stack, or system fallbacks. Verify with `document.fonts.check(...)`
  plus a screenshot; a green computed `fontFamily` alone proves nothing.
- A single-pull snapshot has no time series unless the aggregate carries
  one. `recent_blocks` gives per-block difficulty/tx/time, but spot price
  is current-only — chart it as a gauge/meters against its launch anchor,
  or accumulate points in session state per refresh. Never fabricate a
  backfilled price history.
- Meters need the *equivalent* labeled, not just the fill: show current
  value, launch/anchor value, and both scale bounds, or a 1.6% fill reads
  as broken instead of reciprocal.
- When the same explorer runs on several hosts, label the instance, not
  just the brand: a small host badge by the title (e.g. canonical host
  vs `MIRROR · <host>` with a different tint), a distinct page `<title>`
  per instance, and `noindex` on mirrors so they do not compete with the
  canonical page. One canonical URL gets promoted everywhere; mirrors
  exist for reach/failover, not as rival homes. (CSS `::after` on the
  title is enough for the badge when the DOM is shared across hosts.)
  Color-code by host brand, overriding only the accent tokens in that
  instance's copy: canonical gold `#D4AF5F` (or orange-red if it is not
  canonical), Cloudflare orange `#F6821F` with white badge text, Vercel
  black/white, Netlify teal `#00C7B7`, GitHub slate/white, Streamlit
  red `#FF4B4B`. Keep the product logo/glyph colors untouched — the host
  brand owns the chrome accents, not the product mark.
- A REST gateway in front of the daemon is not a daemon replacement. For
  Fuego, `xfgapi` fans one aggregate pull back out into many REST calls
  and adds its own process/database/wallet coupling, so it is worse as
  the explorer's source of truth. Its one genuinely additive trick is
  continuously polling and storing Hearth price candles; use that only as
  a separate historical-price feed if the gateway runs 24/7, and keep the
  daemon's aggregate summary canonical for the dashboard.
