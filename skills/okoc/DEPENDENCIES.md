# OKOC bundled dependencies

`okoc` is self-contained. Copying this directory alone is enough for the skill to work; the
dependencies below are loaded by relative path from `SKILL.md`.

| Path | Role | Required | Provenance |
|------|------|----------|------------|
| `references/recursive-context-pruning-token-budgeting/SKILL.md` | Context pruning and token budgeting; loaded immediately after okoc | Yes | `Kench001/antigravity-awesome-skills` (per its frontmatter) |
| `references/007/SKILL.md` | Security audit, threat modeling, OWASP, hardening, incident response; loaded on GATE-1 and security-sensitive paths | Conditional | Community skill, author `renat` (per its frontmatter) |
| `references/andrej-karpathy/SKILL.md` | Full Karpathy coding guardrails; the condensed version is embedded in `SKILL.md` | On demand | MIT, `multica-ai/andrej-karpathy-skills` |
| `references/ai-md/SKILL.md` | Structured-label conversion methodology | On demand | Community skill (per its frontmatter) |

The remaining names in the okoc skill chain (`graphify`, `fuego-guardian`, `prompt-library`,
`code-reviewer`, `find-skills`) are workspace skills. They are optional and load only when
installed alongside okoc.

Note: the source installation of `007` lists ten reference documents but ships five. The bundled
copy mirrors the source exactly; the five absent optional documents were not present upstream and
were not fabricated. The core modes, scan scripts, and the five shipped references are intact.

