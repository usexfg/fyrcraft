# Changelog — fuego-maison-brand (agent)

## 2.1.0 — 2026-10-02

Source: the Fuego brand file (voice, vocabulary, naming, logo, external-communications, and palette-direction notes).

### Task list

| Task | Owner | Date | Status |
| --- | --- | --- | --- |
| Map brand file against skill; list additions and conflicts | Claude Sonnet 5.5 | 2026-10-02 | done |
| SKILL.md: Fuego-is-house / XFG-is-ticker naming rule; Maison de XFG downgraded to a logo direction | Claude Sonnet 5.5 | 2026-10-02 | done |
| SKILL.md: register, preferred vocabulary, narrative rules; External Communications; Mark rules; Open Decisions; execution bar | Claude Sonnet 5.5 | 2026-10-02 | done |
| SKILL.md: description rewritten to "Use when…" with metadata.triggers (writing-skills standard) | Claude Sonnet 5.5 | 2026-10-02 | done |
| references/brand-doctrine.md: rewritten — Bank of XFG retired, orange-ban and old palette removed, values point to SKILL.md Visual System | Claude Sonnet 5.5 | 2026-10-02 | done |
| references/brand-audit.md: palette and typography lines synced to Hybrid palette; register, naming, claims, marks, execution items added | Claude Sonnet 5.5 | 2026-10-02 | done |
| references/lexicon.md, phrases.md, campaign-template.md: vocabulary, naming rules, register flags, register and claims fields | Claude Sonnet 5.5 | 2026-10-02 | done |
| Leftover Bank of XFG / Dispatch labels in ad-examples, the-hearth-floor-rename, heatwave-teaser | Claude Sonnet 5.5 | 2026-10-02 | done |
| scripts/audit-brand.sh: all four retired oranges flagged (case-insensitive); Heat Orange token required in theme.dart | Claude Sonnet 5.5 | 2026-10-02 | done |
| README.md: rejected "Maison deXFG" title form corrected; version entry | Claude Sonnet 5.5 | 2026-10-02 | done |

### Not changed (flagged for the user)

- `scripts/new-campaign.sh` and README Quick Start point at `fuego-luxury-brand/`, but this skill's directory is `fuego-maison-brand/`; the script silently falls back to a stub campaign when the template path is missing.
- Canonical ad 2 headline and README inversion line use "deposits" (lexicon: Deposit → Reserve).
- `phrases.md` says "fire without the burn"; SKILL.md and the ads say "heat without the burn".
- `fuego-research` and `fuego-gui` are referenced by SKILL.md but are not installed in this session, so neither could be checked.

### Sign-off

| Gate | Result |
| --- | --- |
| Build compiles | N/A — documentation and shell script only |
| Tests pass | `audit-brand.sh` run against 5 fixture repos — clean, lowercase retired orange, Heat Orange allowed, theme missing Heat Orange, theatre mode with `D84315` — all behaved as expected; `bash -n` clean. No test suite exists for the documents. |
| All tasks done | yes |
