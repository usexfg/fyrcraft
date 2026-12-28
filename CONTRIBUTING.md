# Contributing to FYRCRAFT

FYRCRAFT is a collection of Claude/agent skills for working in the usexfg GitHub
organization: protocol/developer skills, security, brand, creative, and the
`okoc` behavioral baseline.

## Adding or changing a skill

1. Each skill lives in its own directory under `skills/<name>/` with a `SKILL.md`.
2. Keep a skill's scope narrow — one skill, one job. Don't fold unrelated
   behavior into an existing skill; add a new one instead.
3. Update `CHANGELOG.agent.md` with the skill name, date, and status for any
   skill you add, rename, or materially change.
4. If a skill depends on another skill's bundled references (as `okoc` bundles
   `007`, the Karpathy guardrails, and `ai-md`), say so explicitly in its
   `SKILL.md` rather than assuming it's installed.

## Reporting issues

Open an issue describing which skill misbehaved, what you expected, and the
agent/model you were running it with.

## Security

See `SECURITY.md` for how to report a vulnerability in a skill (for example,
one that could be tricked into unsafe tool calls).
