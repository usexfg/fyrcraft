# Example — Hearth AMM Swap → The Hearth Floor

## Before (engineering)

- Screen title: `Hearth AMM Swap`
- Button: `Swap XFG → HEAT`
- Label: `Balance: 12.4 XFG`
- History: `Atomic Swap #a1b2 — Completed`

## After (house)

- Screen title: `The Hearth Floor`
- Button: `Convey`
- Label: `Holdings — 12.4 XFG`
- History: `Ledger — Exchange #a1b2 — Settled`
- Card subtitle: `Where rarity finds its price.` (muted, `Cormorant Garamond`, `11px`)

## UI Changes

- `lib/utils/theme.dart`: palette migrated to Obsidian/Champagne/Midnight Blue
- `lib/screens/heat/hearth_screen.dart` (or `dex/peer_swap_screen.dart`): title + button + labels via lexicon
- `lib/widgets/swap/swap_card.dart`: badge `THE HEARTH FLOOR` in `Muted Gold` at `0.18` opacity border

## Audit

- [x] Timeless — would work in 1965
- [x] Intellectual — assumes reader knows what a floor is
- [x] Elegant — removed "AMM" jargon
- [x] Rarity — floor implies exclusivity, not everyone trades here
- [x] Institution — feels like a private floor, not a DeFi app
- [x] Lexicon — no "AMM" / "Swap" leaking
- [x] Loupe — 200% still crisp
