# Chart Doctrine — The Quotation Board

Surveyed: Binance (Classic/Advanced/Fullscreen), Coinbase Advanced (modular, TradingView), Kraken Pro (Simple/Advanced/Terminal presets), Bybit, OKX. All five converge on one layout. The house adopts the layout and re-dresses it. A quotation board in a private bank, not a casino floor.

## The Canonical Floor (desktop, wide)

```
┌──────────────────────────────────────────────────────────┐
│ PAIR · last · 24h Δ · 24h H/L · 24h vol        (stats strip)│
├──────────┬──────────────────────────────┬────────────────┤
│ asks     │                              │  pair selector │
│ ───────  │      CANDLE CHART            │  Acquire /     │
│ bids     │      + volume + MA trio      │  Release panel │
│ ───────  │                              │                │
│ trades   │      depth tab               │  balances      │
│ feed     │                              │                │
├──────────┴──────────────────────────────┴────────────────┤
│ LEDGER — open orders · fills · history                   │
└──────────────────────────────────────────────────────────┘
```

Zones, left to right, top to bottom. No zone moves. Mobile collapses to one column: mini chart → entry → condensed book → ledger.

1. **Stats strip** — pair, last price, 24h change, 24h high/low, 24h volume. One line. Muted sans, tabular numerals. No sparklines here; restraint.
2. **Book (left)** — asks above, bids below, spread line between. Ladder format, price / amount / total. Depth bars behind rows at ≤10% opacity.
3. **Chart (center)** — candles + volume + MA trio. Timeframes `1H 4H 1D 1W 1M`. No sub-hour frames: Fuego blocks target 480s and the book is thin — minute candles are noise theater.
4. **Entry (right)** — Acquire / Release tabs (never Buy/Sell green-red buttons), Limit / Market only, price / amount / total, balance line, percentage rail 25/50/75/100%. Fee stated plainly: swaps 1% per side, Hearth fills flat 1.0%. No gas control. No leverage selector — there is no leverage in this house.
5. **Ledger (bottom)** — open orders, fills, history. One word. Canceled orders need no modal theatrics; one quiet confirm.
6. **Trades feed** — price / qty / time with ↑↓ arrow. Arrow carries direction, never color alone.

## Candle Law (house palette only)

- **Rising:** Champagne Gold `#C5A059`, filled.
- **Falling:** hollow — Warm Obsidian fill, Muted Gold `#8C734B` border.
- Filled vs hollow passes the B&W test by construction. No green. No red for down-moves (Signal Red `#7A1C1C` is error-only: failed fills, nothing else).
- **Volume:** same scheme at 35% opacity, aligned under price.
- **Grid:** Muted Gold at 0.08. Crosshair: Champagne, 1px. Last-price line: Champagne dashed.
- **MA trio** (Binance convention, house colors): MA7 Cream Parchment, MA25 Muted Gold, MA99 Midnight Blue `#3D5A80`.
- **Depth:** cumulative stair, bid Champagne at 12% fill, ask Muted Gold at 12% fill. No rainbow gradient fill.
- **Indicators allowed:** MA trio, RSI, MACD. Nothing else without a written reason. No indicator soup.
- **HEARTH chart only:** thin dotted Cream line at `P_clear` (clearing price). The spread between fill and `P_clear` is LP income — show it, do not explain it twice.
- **Asset colors:** XFG-denominated figures and pair marks may wear Ember Fire `#E8622C`; HEAT figures and marks wear White Flame `#EAF6F9` / Glacial Aqua `#9FD4DE`. Candle bodies never do — candles are market truth under candle law, not asset branding.

## Forbidden on the Floor

Leverage sliders, funding countdowns, P&L in neon, gradient CTA buttons, gas/priority selectors, order-book heatmaps in spectral color, six-chart grids, scalp timeframes, emoji in pair names, exclamation in stats. If it belongs in a casino, it does not belong here.

## Audit Line

- [ ] **Quotation board** — canonical zones in order, candle law (gold filled up / hollow down), max 3 indicators, fee stated, no leverage/gas widgets, B&W-passing?
