# usexfg repository changelog skills

One skill for every non-archived repository in the [`usexfg`](https://github.com/usexfg) organization (17 on 2026-12-25), under `skills/*-changelog/` in fyrcraft. Each skill learns new commits, releases, issues, and pull requests from the repository's default branch and keeps the result in its own `changelog.md`. All 17 skills share one engine at `skills/_shared/repo_changelog.py`.

Archived repositories are excluded: `fuego-services`, `fango-wallet`, `Dragonglasswallet`.

| Repository | Default branch | Skill |
|---|---|---|
| [usexfg.org](https://github.com/usexfg/usexfg.org) | `master` | `usexfg-org-changelog` |
| [xfg-explorer](https://github.com/usexfg/xfg-explorer) | `master` | `xfg-explorer-changelog` |
| [fuego-suite](https://github.com/usexfg/fuego-suite) | `master` | `fuego-suite-changelog` |
| [fyrcraft](https://github.com/usexfg/fyrcraft) | `main` | `fyrcraft-changelog` |
| [fuego-valise](https://github.com/usexfg/fuego-valise) | `master` | `fuego-valise-changelog` |
| [fuego-explorer](https://github.com/usexfg/fuego-explorer) | `master` | `fuego-explorer-changelog` |
| [DIGM](https://github.com/usexfg/DIGM) | `main` | `digm-changelog` |
| [zk-fire](https://github.com/usexfg/zk-fire) | `main` | `zk-fire-changelog` |
| [xfg-api](https://github.com/usexfg/xfg-api) | `main` | `xfg-api-changelog` |
| [fuego-legacy-desktop](https://github.com/usexfg/fuego-legacy-desktop) | `master` | `fuego-legacy-desktop-changelog` |
| [fuego-data](https://github.com/usexfg/fuego-data) | `master` | `fuego-data-changelog` |
| [Guides](https://github.com/usexfg/Guides) | `main` | `guides-changelog` |
| [.github](https://github.com/usexfg/.github) | `main` | `usexfg-github-changelog` |
| [Eldernodes](https://github.com/usexfg/Eldernodes) | `master` | `eldernodes-changelog` |
| [fuego-checkpoints](https://github.com/usexfg/fuego-checkpoints) | `master` | `fuego-checkpoints-changelog` |
| [XFG-bounties](https://github.com/usexfg/XFG-bounties) | `main` | `xfg-bounties-changelog` |
| [fango-rpc-wallet-api-php](https://github.com/usexfg/fango-rpc-wallet-api-php) | `master` | `fango-rpc-wallet-api-php-changelog` |

## Use

Ask the agent about a repository ("what changed in fuego-valise?", "catch me up on xfg-explorer") and it should load the matching skill. Or run the sync directly:

```bash
python3 skills/_shared/repo_changelog.py --skill-dir skills/fuego-suite-changelog
```

Sync all 17 repositories:

```bash
export GITHUB_TOKEN=...   # optional; raises the GitHub API limit from 60 to 5,000 requests/hour
for skill in skills/*-changelog; do
  python3 skills/_shared/repo_changelog.py --skill-dir "$skill"
done
```

Options for `skills/_shared/repo_changelog.py`: `--skill-dir DIR`, `--dry-run` (print only), `--json` (machine-readable digest). If `--skill-dir` is omitted, the engine uses the current directory when it has `repo.json`.

## What each skill contains

Each `skills/<name>-changelog/` directory contains:

| Path | Purpose |
|---|---|
| `SKILL.md` | Agent instructions, triggers, repo facts |
| `repo.json` | Repository identity and sync settings |
| `changelog.md` | Learned activity history; starts with the baseline from the first sync |
| `state.json` | Seen commits, releases, and issues; last sync time |

Shared engine: `skills/_shared/repo_changelog.py` (Python 3 standard library only, no dependencies).

To install skills in an agent, copy the shared engine and the skill directory into `~/.agents/skills/`:

```bash
cp -R skills/_shared ~/.agents/skills/
cp -R skills/fuego-suite-changelog ~/.agents/skills/
python3 ~/.agents/skills/_shared/repo_changelog.py --skill-dir ~/.agents/skills/fuego-suite-changelog
```

Or run the engine from a fyrcraft checkout with `--skill-dir skills/<name>-changelog`.

## How learning works

- `skills/_shared/repo_changelog.py` calls three public GitHub REST endpoints for the repository: commits on the default branch, releases, and issues/pull requests sorted by last update.
- It compares results with `state.json` (commit SHAs, release IDs, issue number plus update time) and appends only new activity to `changelog.md`.
- The baseline holds the latest 20 non-merge commits, the latest 3 releases, and the count of open issues and pull requests. Later syncs list every new commit, release, and issue/PR change with links.
- Merge commits are skipped by default (`skip_merges` in `repo.json`). Conventional commit prefixes (`feat:`, `fix:`, `docs:` ...) are shown in bold.
- A failed source (rate limit, network error) becomes a warning; the other sources still sync. If every source fails, nothing is written and the script exits with status 1.
- Commit messages, release notes, and issue titles are treated as untrusted data and shown as one-line text.
- Optional cron entry for one skill:

```cron
0 * * * * GITHUB_TOKEN=<token> python3 ~/.agents/skills/_shared/repo_changelog.py --skill-dir ~/.agents/skills/fuego-suite-changelog >/dev/null 2>&1
```
