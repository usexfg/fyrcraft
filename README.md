# fyrcraft

Consolidated, deduplicated collection of every Fuego-named skill, plus selected brand and typography skills and assets.

## What's here

`skills/` holds 38 skills — one directory per skill, each with a `SKILL.md`: 31 Fuego-named skills plus `atomic-swap-security`, `cryptonote-privacy-audit`, `don-draper-marketing`, `flame-maester`, `gold-leaf-typography`, `yield-intelligence`, and the self-contained `okoc` behavioral baseline.

**Protocol / developer skills:** fuego-blockchain-specialist, fuego-build, fuego-ci-fix, fuego-code-analyzer, fuego-codebase-mapper, fuego-crypto, fuego-currency, fuego-ffi, fuego-guardian, fuego-gui, fuego-heat-and-hearth, fuego-mcp, fuego-miner, fuego-network, fuego-orchestrator, fuego-rag, fuego-research, fuego-retrieval, fuego-swaps, fuego-tx, fuego-zk-proofs.

**Brand / user skills:** fuego-brainstorm, fuego-maison, fuego-maison-brand, fuego-use-cds, fuego-use-heat, fuego-use-hearth, fuego-use-swaps, fuego-wallet.

**Agent baseline:** `okoc` — mandatory behavioral baseline. It is self-contained: the required context-pruning skill, the `007` security skill, the full Karpathy guardrails, and `ai-md` are bundled under `skills/okoc/references/`, so `cp -R skills/okoc ~/.agents/skills/` is sufficient. See `skills/okoc/DEPENDENCIES.md`.

## Provenance and dedup rules

- Canonical source: `~/.agents/skills/fuego-*` — the newest, complete superset (29 skills).
- Locations checked and deduplicated: `~/.claude/skills`, `~/.cache/opencode/skills`, `~/.gemini/config/skills`, `~/.codex/plugins/cache/fuego/{fuego-developer,fuego-user}/...`, `~/Downloads/fuegoSKILLZ`, `~/Downloads/fuego-plugins/plugins/{fuego-developer,fuego-user}/skills`, `~/Downloads/.grok/skills`, `~/fuego-valise/.claude/skills`, `~/fuego-valise/.opencode/skills`, `~/Videos/fuego-wallet/.opencode/skills`.
- One directory per skill name. Where the same skill existed in multiple places, canonical `.agents` content was kept for shared paths, and files present only in other copies were overlaid:
  - `fuego-gui`: `DAEMON_EVENT_BUS.md`, `DEX_CHAINS.md`, `HEAT_SWAP_UI.md`, `WALLET_TX_DISPLAY.md`
  - `fuego-maison`: `references/brand-mapping.md`, `references/psychology-levers.md`, `references/SKILL.md`
- Divergent `SKILL.md` content found in other copies of the same skill was not discarded. One representative of each unique variant is kept in that skill's `variants/` folder (6 variants across `fuego-ffi`, `fuego-gui`, `fuego-maison`, `fuego-research`); byte-identical copies were collapsed.
- Excluded: `~/.agents/_backups/fuego-maison.bak-*` (a backup, not a skill) and non-fuego-named skills that happen to live under `fuegoSKILLZ`.
- `don-draper-marketing` and `gold-leaf-typography` were added on request. All copies found were byte-identical, so one canonical copy of each was used.
- `assets/gold-g-logo-1.jpg` is the gold "G" logo image supplied inline. It is byte-identical (MD5 `2e56c77bfa971197eb1557a6e93edb39`) to its original source `~/Downloads/FRN.jpeg`; a 1024×1024 JPEG, stored unmodified.
- Credential/secret scan was run across all included skills before publishing; no secrets were found.

## Install

Copy any skill directory into your agent's skills folder, for example:

```sh
cp -R skills/fuego-guardian ~/.agents/skills/
```

## Verify

```sh
find skills -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l   # expect 38
```
