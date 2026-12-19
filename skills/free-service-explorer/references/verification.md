# Verification recipes

Concrete checks for a published free-service explorer. Adapt the selectors
and endpoint names to the app.

## 1. Op-level checks (server side)

```bash
curl -s "$APP_URL/api/getSummary" -H "Authorization: Bearer $TOKEN" \
  | python3 -c 'import sys,json; d=json.load(sys.stdin); v=d.get("value",d);
print("ok", d.get("ok"));
print("groups", sorted(v.keys()));
print("supply", v.get("xfg_supply"));
print("recent", len(v.get("recent_blocks") or []))'
```

Assert invariants, not just presence:

```python
assert s["total_supply"] + s["remaining_supply"] == s["max_supply"]
assert rb[0]["height"] == height - 1
assert [b["height"] for b in rb] == sorted((b["height"] for b in rb), reverse=True)
assert len({b["height"] for b in rb}) == len(rb)
```

## 2. Anonymous render probe (browser)

Open the public URL logged out. Then, in the app frame:

```js
const app = document.getElementById('app').innerText;
const order = Array.from(
  document.querySelectorAll('.card-title, .hero-label')
).map(e => e.textContent.trim());
const tableRows = document.querySelectorAll('table tbody tr').length;
const img = document.querySelector('img.logo');
const overflow =
  document.documentElement.scrollWidth - document.documentElement.clientWidth;
({
  hasHero: app.includes('EXPECTED HERO NUMBER'),
  order,
  tableRows,
  logoLoaded: !img || (img.complete && img.naturalWidth > 0),
  overflow,
  emDash: /[\u2014\u2013]/.test(app),
});
```

Pass conditions: expected card order, expected row count, `overflow == 0`,
`logoLoaded`, `emDash == false`, and no console errors.

## 3. Publish and poll

```bash
# save (whole tree)
curl -s -X PUT "$API/app/$APP_ID" \
  -H "Authorization: Bearer $TOKEN" \
  -H "If-Match: W/\"$REV\"" \
  -H "Idempotency-Key: deploy-$REV-$(date +%s)" \
  -H "Content-Type: application/json" \
  --data-binary @payload.json

# poll
curl -s "$API/api/v1/app-builds/$BUILD_ID" -H "Authorization: Bearer $TOKEN" \
  | python3 -c 'import sys,json; d=json.load(sys.stdin); print(d["state"], d.get("activeRevision"), d.get("error"))'
```

Only `published` is live. `resolving` and `building` mean wait; `failed`
means read `error` and fix the source.

## 4. Bridge allowlist

```js
const ALLOWED = new Set(['/get_network_summary', '/getheight', '/getinfo', '/peers']);

if (req.method === 'POST' && ALLOWED.has(new URL(req.url, 'http://x').pathname)) {
  forward();
} else if (req.method === 'GET' && ['/', '/status'].includes(req.url)) {
  statusPage();
} else {
  res.writeHead(403).end('read-only');
}
```

Never forward wallet, send, admin, or control paths through a public tunnel.
