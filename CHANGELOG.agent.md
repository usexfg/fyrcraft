# Agent changelog

## Per-repo activity changelog skills with one shared engine

- Start date: 2026-12-26
- Owner: Buffy (Freebuff)
- Status: DONE — 17 changelog skills added to `skills/`; one shared engine at `skills/_shared/repo_changelog.py`; checks pass

| # | Task | Owner/agent | Date | Status |
|---|------|-------------|------|--------|
| 1 | Add all 17 `*-changelog` skills into `skills/` with `SKILL.md`, `repo.json`, `changelog.md`, and `state.json`; omit per-skill `scripts/learn.py` copies | Buffy (Freebuff) | 2026-12-26 | DONE |
| 2 | Add the shared sync engine `skills/_shared/repo_changelog.py`; `--skill-dir` selects a skill, and an omitted flag uses cwd when it has `repo.json` | Buffy (Freebuff) | 2026-12-26 | DONE |
| 3 | Update all 17 `SKILL.md` workflows, file tables, and cron examples to use the shared engine; remove the stale `scripts/learn.py` path from the description tail | Buffy (Freebuff) | 2026-12-26 | DONE |
| 4 | Add `skills/README.md`; update root `README.md` inventory and install notes | Buffy (Freebuff) | 2026-12-26 | DONE |
| 5 | Verify with `py_compile`, structure checks, mocked engine tests, and a live dry-run; seed all 17 changelog/state baselines with the shared engine | Buffy (Freebuff) | 2026-12-26 | DONE |

### Assumptions

- The shared engine lives at `skills/_shared/repo_changelog.py`; copying one skill directory alone needs `skills/_shared` too, or run the engine from a fyrcraft checkout.
- Skill frontmatter names, risk, source, and repository facts are unchanged. The trailing sync-engine sentence in each `description` now names the shared engine instead of `scripts/learn.py`, so no stale path remains.
- The existing tree held 39 skills, not 38: `free-service-explorer` was missing from the root README. Adding 17 changelog skills gives 56, so the README and verify command now expect 56 and list `free-service-explorer` under other skills.
- `changelog.md` headers and the engine's new-file header point to the shared engine. The PR branch runs the shared engine for all 17 skills to seed each `changelog.md` and `state.json`; the baseline is dated when that sync runs.

### Sign-off

| Gate | Result |
|------|--------|
| Build compiles | N/A — skills and docs; `python3 -m py_compile skills/_shared/repo_changelog.py` passes |
| Tests pass | Mocked engine tests pass (new commit, no-change, dry-run, cwd default); structure check passes (17 skills, 4 files each, one engine, 0 `learn.py` copies, 56 total); live dry-run prints `No new activity for usexfg/fuego-suite (master) since 2026-12-25T09:21:13Z.` |
| All tasks done | YES |

Signed: Buffy (Freebuff), 2026-12-26. OKOC gates applied (GATE-2 this entry, GATE-3 assumptions stated, GATE-4 evidence-backed verification).

## README brought current to shipped skill tree

- Start date: 2026-12-06
- Owner: Tinsel Alpha Free via OpenCode

| # | Task | Owner/agent | Date | Status |
|---|------|-------------|------|--------|
| 1 | Audit `skills/` tree, git history, and root files against README | Tinsel Alpha Free via OpenCode | 2026-12-06 | DONE |
| 2 | Correct skill counts, category lists, and provenance in README | Tinsel Alpha Free via OpenCode | 2026-12-06 | DONE |
| 3 | Verify README inventory against tree with a check that fails on drift | Tinsel Alpha Free via OpenCode | 2026-12-06 | DONE |

### Sign-off

| Gate | Result |
|------|--------|
| Build compiles | N/A — docs-only change; skill-count check passes (38) |
| Tests pass | Inventory check passes; removing a skill name makes it fail, as required |
| All tasks done | YES |

Signed: Tinsel Alpha Free via OpenCode, 2026-12-06. OKOC gates applied (GATE-2 this entry, GATE-3 assumptions stated before editing, GATE-4 evidence-backed verification).
