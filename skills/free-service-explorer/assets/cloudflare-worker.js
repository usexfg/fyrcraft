// Cloudflare Worker bridge — read-only allowlist proxy in front of the
// public tunnel, for hosting the explorer on Cloudflare Pages/Workers
// instead of Charming. Same contract as bridge.mjs: only the endpoints
// the app needs are forwarded, everything else is 403.
//
// Bindings / vars to set (wrangler.toml or dashboard):
//   UPSTREAM_ORIGIN  the tunnel's public HTTPS origin (no trailing slash)
//   ALLOWED_ORIGIN   your Pages origin, for CORS (e.g. https://<project>.pages.dev)

const ALLOWED = new Set(['/get_network_summary', '/getheight', '/getinfo', '/peers']);

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const cors = {
      'Access-Control-Allow-Origin': env.ALLOWED_ORIGIN || '*',
      'Access-Control-Allow-Methods': 'POST, OPTIONS',
      'Access-Control-Allow-Headers': 'content-type',
      Vary: 'Origin',
    };

    if (req.method === 'OPTIONS') {
      return new Response(null, { headers: cors });
    }
    if (req.method !== 'POST' || !ALLOWED.has(url.pathname)) {
      return Response.json(
        { status: 'ERROR', error: 'Endpoint not exposed by this bridge' },
        { status: 403, headers: cors },
      );
    }

    const upstream = await fetch(env.UPSTREAM_ORIGIN + url.pathname, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: await req.text(),
    });
    return new Response(upstream.body, {
      status: upstream.status,
      headers: { ...cors, 'content-type': 'application/json', 'cache-control': 'no-store' },
    });
  },
};
