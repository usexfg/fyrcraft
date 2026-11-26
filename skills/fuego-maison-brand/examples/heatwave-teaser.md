# Example — v1.11 Heatwave Teaser (Don Draper, 3 Ads)

Campaign: `Heatwave — Bank of XFG / ΗΞΔŦ`
Note: shipped under the retired name Bank of XFG — read as Fuego Reserve. Ad 2's subhead is loud-register (see `references/phrases.md` register flags).
Type: teaser (pre-release)
Status: shipped as `docs/marketing/HEATWAVE_TEASER.md` in `54b7381`

## Ad 1 — Exclusivity

**Headline:** The warmth you don't feel.

**Subhead:** Not for everyone. Never was.

**Body:**
Atomic swaps don't announce themselves.
They arrive like a hand-crafted timepiece — silent, precise, uncompromising.

**Inversion:** No announcement → rarity.

**CTA:** Reserve.

## Ad 2 — Artistry

**Headline:** Not chartered. Not connected. Not concerned.

**Subhead:** We give zero fux about being linked to domino banks on their way out.

**Body:**
A charter connects you to every other charter.
We chose the other path — sound money, private by design.

**Inversion:** No charter → independence.

**CTA:** Observe.

## Ad 3 — Privacy

**Headline:** Unapologetically private — remarkably rare.

**Subhead:** ΗΞΔŦ — heat without the burn.

**Body:**
Wealth whispers. If yours shouts, it isn't wealth.
The Hearth Floor is where rarity finds its price — quietly.

**Inversion:** No surveillance → dignity.

**CTA:** Enter the floor.

## Automation

`.github/workflows/heatwave-teaser.yml` — scheduled `0 12 26 8 *`, `workflow_dispatch`, secrets via `secrets.*`.

## Audit Notes

- All three sell identity, not APY/TPS.
- Palette: Obsidian / Champagne / Midnight Blue only.
- Type: Cormorant headline + Inter body + muted Plex Mono for provenance.
- Each passes Loupe + B&W test.
