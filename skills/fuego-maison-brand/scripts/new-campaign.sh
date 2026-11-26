#!/usr/bin/env bash
# new-campaign.sh — Scaffold docs/marketing/<CAMPAIGN>/ from template
# Usage: ./scripts/new-campaign.sh <campaign-name> [type: teaser|house|product]
set -euo pipefail

NAME="${1:-}"
TYPE="${2:-teaser}"
if [ -z "$NAME" ]; then
  echo "Usage: $0 <campaign-name> [teaser|house|product]"
  echo "Example: $0 heatwave teaser"
  exit 1
fi

SLUG="$(echo "$NAME" | tr '[:upper:]' '[:lower:]' | tr ' ' '-' | tr -cd 'a-z0-9-')"
ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
DEST="$ROOT/docs/marketing/$SLUG"
TEMPLATE="$ROOT/.opencode/skills/fuego-luxury-brand/references/campaign-template.md"

mkdir -p "$DEST"
if [ -f "$TEMPLATE" ]; then
  cp "$TEMPLATE" "$DEST/campaign.md"
else
  echo "# Campaign: $SLUG" > "$DEST/campaign.md"
  echo "Type: $TYPE" >> "$DEST/campaign.md"
fi

cat > "$DEST/README.md" <<EOF
# Campaign — $SLUG

Type: $TYPE
Status: draft

See \`campaign.md\` (from references/campaign-template.md).
Fill Headline / Subhead / Body / Visual / Inversion / CTA per Don Draper rules.

Audit: run \`~/.opencode/skills/fuego-luxury-brand/scripts/audit-brand.sh\`
EOF

echo "Scaffolded: $DEST/"
ls -la "$DEST/"
echo ""
echo "Next: edit $DEST/campaign.md per references/campaign-template.md"
echo "Then: audit-brand.sh && commit as feat(campaign): $SLUG"
