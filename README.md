# FYRCRAFT

Collection of Fuego skills.  Selective security, brand, creative, and agent-baseline skills for working with agents in the USEXFG GitHub organization.

## What's here

`skills/` holds 56 skills — one directory per skill, each with a `SKILL.md`: 

31 Fuego-named skills,

plus
`atomic-swap-security`, `cryptonote-privacy-audit`, `don-draper-marketing`, `flame-maester`, `gold-leaf-typography`, `yield-intelligence`, and the self-contained `okoc` behavioral baseline.

**Protocol / developer skills (23):** fuego-add-swap-chain, fuego-add-swap-evm-chain, fuego-blockchain-specialist, fuego-build, fuego-ci-fix, fuego-code-analyzer, fuego-codebase-mapper, fuego-crypto, fuego-currency, fuego-ffi, fuego-guardian, fuego-gui, fuego-heat-and-hearth, fuego-mcp, fuego-miner, fuego-network, fuego-orchestrator, fuego-rag, fuego-research, fuego-retrieval, fuego-swaps, fuego-tx, fuego-zk-proofs.

**Brand / user skills (8):** fuego-brainstorm, fuego-maison, fuego-maison-brand, fuego-use-cds, fuego-use-heat, fuego-use-hearth, fuego-use-swaps, fuego-wallet.

**Security / audit skills (2):** atomic-swap-security, cryptonote-privacy-audit.

**Other skills (5):** don-draper-marketing, flame-maester, free-service-explorer, gold-leaf-typography, yield-intelligence.

**Repository changelog skills (17):** one `*-changelog` skill per non-archived usexfg repository, sharing one engine at `skills/_shared/repo_changelog.py`. See [`skills/README.md`](skills/README.md) for the list.

**Agent baseline (1):** `okoc` — mandatory behavioral baseline. It is self-contained: the required context-pruning skill, the `007` security skill, the full Karpathy guardrails, and `ai-md` are bundled under `skills/okoc/references/`, so `cp -R skills/okoc ~/.agents/skills/` is sufficient. See `skills/okoc/DEPENDENCIES.md`. The repository root `AGENTS.md` mandates this skill for every agent session and for any pull request or direct commit to `main`.

## Provenance and dedup rules

- Canonical source for the initial collection: `~/.agents/skills/fuego-*` — the newest, complete superset at dedup time (29 skills).
- Locations checked and deduplicated: `~/.claude/skills`, `~/.cache/opencode/skills`, `~/.gemini/config/skills`, `~/.codex/plugins/cache/fuego/{fuego-developer,fuego-user}/...`, `~/Downloads/fuegoSKILLZ`, `~/Downloads/fuego-plugins/plugins/{fuego-developer,fuego-user}/skills`, `~/Downloads/.grok/skills`, `~/fuego-valise/.claude/skills`, `~/fuego-valise/.opencode/skills`, `~/Videos/fuego-wallet/.opencode/skills`.
- One directory per skill name. Where the same skill existed in multiple places, canonical `.agents` content was kept for shared paths, and files present only in other copies were overlaid:
  - `fuego-gui`: `DAEMON_EVENT_BUS.md`, `DEX_CHAINS.md`, `HEAT_SWAP_UI.md`, `WALLET_TX_DISPLAY.md`
  - `fuego-maison`: `references/brand-mapping.md`, `references/psychology-levers.md`, `references/SKILL.md`
- Divergent `SKILL.md` content found in other copies of the same skill was not discarded. One representative of each unique variant is kept in that skill's `variants/` folder (6 variants across `fuego-ffi`, `fuego-gui`, `fuego-maison`, `fuego-research`); byte-identical copies were collapsed.
- Excluded during the initial dedup: `~/.agents/_backups/fuego-maison.bak-*` (a backup, not a skill) and non-fuego-named skills that happen to live under `fuegoSKILLZ`.
- `don-draper-marketing` and `gold-leaf-typography` were added on request. All copies found were byte-identical, so one canonical copy of each was used.
- `assets/gold-g-logo-1.jpg` was added with the typography skill on 2026-11-25 and removed on 2026-11-28. No `assets/` directory is shipped.
- The 2026-11-28 upload batch added `atomic-swap-security`, `cryptonote-privacy-audit`, `flame-maester`, `yield-intelligence`, `fuego-add-swap-chain`, and `fuego-add-swap-evm-chain`, bringing the Fuego-named count from 29 to 31. `cryptonote-privacy-audit` was restructured into its current layer-based layout on 2026-12-03.
- `okoc` and the root `AGENTS.md` were added on 2026-12-06. okoc bundles its dependencies under `skills/okoc/references/` instead of referencing machine-local skill folders; the bundled `007` runtime audit log was cleared of machine-specific scan paths before publishing.
- Pattern-based credential/secret scans were run over the collection at initial publishing and again over the okoc batch on 2026-12-06; no secrets were found.

## Install

Install the `okoc` baseline first, then copy any other skill directory into your agent's skills folder:

```sh
cp -R skills/okoc ~/.agents/skills/
cp -R skills/fuego-guardian ~/.agents/skills/
```

Changelog skills need the shared engine too: copy `skills/_shared` along with any `skills/*-changelog` directory.

## Verify

```sh
find skills -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l   # expect 56
test -s skills/okoc/references/recursive-context-pruning-token-budgeting/SKILL.md
test -s skills/okoc/references/007/SKILL.md
```
