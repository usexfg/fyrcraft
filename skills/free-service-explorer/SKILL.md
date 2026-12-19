---
name: free-service-explorer
description: Build a free-tier public explorer or stats app for a self-hosted service from one aggregate RPC snapshot. Use when the user wants a public dashboard, explorer, status page, or agent-facing stats app for a node, daemon, indexer, or API without paid hosting, fan-out RPC calls, or a build step.
version: "1.1.0"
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
Template sources live in `assets/charming-app/` — copy them, replace the
`YOUR-TUNNEL-ORIGIN` / `YOUR-APP-URL` placeholders, publish, verify.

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

Copy `assets/charming-app/{package.json,server.js,ui.js,styles.css}` into
a working directory and replace `https://YOUR-TUNNEL-ORIGIN` with your
tunnel origin in **both**:

- `package.json` → `charming.permissions.server.fetch`
- `server.js` → `FUEGO_RPC_URL`

Rebrand if it is not a Fuego node page: `charming.name` in
`package.json`, the `<h1>` in `ui.js` `frame()`, and the card/row labels.
Keep the structure: hero (TVL) → difficulty chart → epoch audit → supply
(incl. circulating) → HEAT collateral → FCI (hearthstone first row) →
Hearth Floor flanked by the two 0–8 spot meters → v12 pair
(CDs + Aliases under one banner) → recent blocks table → block activity
chart (txn bars + block-time vs target) → Protocol Held with composition
bar. `ui.js` embeds the emblem as a chunked base64 data URI because the
runtime stores text files only — swap that string if you rebrand the logo.
Syntax-check before every publish: `node --check ui.js`.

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
