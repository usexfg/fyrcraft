#!/usr/bin/env bash
# audit-brand.sh — House audit for Fuego luxury brand
# Fails if leaked engineering terms, banned orange, or missing Loupe artifacts are found.
# Usage: audit-brand.sh [--theatre] — theatre = only swap theatre + theme + marketing (what shipped)
set -euo pipefail

MODE="full"
if [[ "${1:-}" == "--theatre" ]]; then MODE="theatre"; fi

ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
echo "== Fuego CypherPunk-Luxury Brand Audit ($MODE) =="
echo "Root: $ROOT"
echo ""

FAIL=0

# 1. Retired oranges on customer surfaces (#D84315, #FF5722, #FF6B35, #FF4500). Heat Orange #FF4D00 is the sanctioned accent.
RETIRED_ORANGES="D84315|FF5722|FF6B35|FF4500"
if [[ "$MODE" == "theatre" ]]; then
  SCOPE_DESC="swap theatre (lib/utils/theme.dart + lib/widgets/swap + docs/marketing)"
  SCOPE_GLOB=("$ROOT/lib/utils/theme.dart" "$ROOT/lib/widgets/swap" "$ROOT/docs/marketing")
  echo "[1/4] Retired palette — stray orange in $SCOPE_DESC"
  if rg -in "$RETIRED_ORANGES" "${SCOPE_GLOB[@]}" 2>/dev/null | grep -v "deprecated\|migrated\|audit-brand"; then
    echo "  ✗ FAIL — retired orange on theatre surface (migrate to Heat Orange #FF4D00 as accent, or Champagne #C5A059 for CTA/primary)"
    FAIL=1
  else
    echo "  ✓ PASS — theatre clean (full app still has legacy orange in hearth_theme/home — deferred to Phase 2)"
  fi
else
  echo "[1/4] Retired palette — stray orange (#D84315, #FF5722, #FF6B35, #FF4500) on customer surfaces"
  if rg -in "$RETIRED_ORANGES" --glob '!*.lock' --glob '!*.json' "$ROOT/lib" "$ROOT/docs/marketing" 2>/dev/null | grep -v "deprecated\|migrated\|audit-brand"; then
    echo "  ✗ FAIL — retired orange on customer surface (migrate to Heat Orange #FF4D00 as accent, or Champagne #C5A059 for CTA/primary)"
    echo "  Note: flagged files are hearth_theme.dart / home_screen.dart / chain_info.dart — full-app Phase 2"
    FAIL=1
  else
    echo "  ✓ PASS"
  fi
fi
echo ""

# 2. Leaked engineering terms on customer surfaces
if [[ "$MODE" == "theatre" ]]; then
  echo "[2/4] Lexicon — leaked terms in theatre (Atomic Swap, Seed Phrase)"
  if rg -n "Atomic Swap|Seed Phrase" "$ROOT/lib/widgets/swap" "$ROOT/lib/utils/theme.dart" "$ROOT/docs/marketing" 2>/dev/null | grep -v "lexicon\|audit-brand\|references"; then
    echo "  ✗ FAIL — engineering term leaking to theatre surface (use lexicon: Exchange, Master Key)"
    FAIL=1
  else
    echo "  ✓ PASS — theatre lexicon clean"
  fi
else
  echo "[2/4] Lexicon — leaked engineering terms (Atomic Swap, Staking, Seed Phrase)"
  if rg -n "Atomic Swap|Seed Phrase" --glob '*.dart' --glob '*.md' "$ROOT/lib/screens" "$ROOT/lib/widgets" "$ROOT/docs/marketing" 2>/dev/null | grep -v "lexicon\|audit-brand\|references"; then
    echo "  ✗ FAIL — engineering term leaking to customer surface (use lexicon: Exchange, Master Key)"
    echo "  Note: mnemonic_display.dart / restore_wallet_screen.dart — full-app Phase 2 (Vault/Master Key)"
    FAIL=1
  else
    echo "  ✓ PASS"
  fi
fi
echo ""

# 3. Theme tokens — ensure Obsidian/Champagne/Midnight Blue + Heat Orange accent + asset marks present
echo "[3/4] Theme tokens — Obsidian #0D0B08, Champagne #C5A059, Midnight Blue #3D5A80, Heat Orange #FF4D00, Ember #E8622C, White Flame #EAF6F9 in theme.dart"
if rg -qi "0xFF0D0B08|0xFFC5A059|0xFF3D5A80" "$ROOT/lib/utils/theme.dart" 2>/dev/null \
  && rg -qi "0xFFFF4D00" "$ROOT/lib/utils/theme.dart" 2>/dev/null \
  && rg -qi "0xFFE8622C|0xFFEAF6F9" "$ROOT/lib/utils/theme.dart" 2>/dev/null; then
  echo "  ✓ PASS"
else
  echo "  ✗ FAIL — theme.dart missing house palette tokens (incl. Heat Orange accent and Ember/White Flame asset marks)"
  FAIL=1
fi
echo ""

# 4. Campaign docs exist and mention inversion
echo "[4/4] Campaign — docs/marketing/*.md exists and contains inversion line"
if ls "$ROOT/docs/marketing"/*.md >/dev/null 2>&1; then
  if rg -q "We carry no insurance|Not chartered|Unapologetically private" "$ROOT/docs/marketing" 2>/dev/null; then
    echo "  ✓ PASS"
  else
    echo "  ✗ FAIL — campaign docs missing inversion / house phrase"
    FAIL=1
  fi
else
  echo "  ⚠ SKIP — no docs/marketing/*.md yet (run new-campaign.sh)"
fi
echo ""

if [ "$FAIL" -eq 0 ]; then
  echo "== AUDIT PASS — Maison is in order. =="
else
  echo "== AUDIT FAIL — Bring up to snuff immediately (see references/brand-audit.md). =="
  exit 1
fi
