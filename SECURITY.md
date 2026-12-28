# Security Policy

FYRCRAFT skills direct AI agents to read, write, and sometimes push code in the
usexfg organization's repositories. A vulnerability here is any skill instruction
that could cause an agent to bypass review, leak secrets, or take a destructive
or irreversible action without the operator's explicit approval.

## Reporting a vulnerability

Do not open a public GitHub issue for a security vulnerability.

Report privately via Discord (https://discord.gg/5UJcJJg, DM a maintainer) or
email the maintainers listed on https://usexfg.org.

Include:

- Which skill (`skills/<name>/SKILL.md`) is affected
- The exact instruction or prompt pattern that triggers the issue
- What an agent following it would do, and why that's unsafe

## Response

We aim to acknowledge reports within 7 days and to fix or retire the affected
skill before any public write-up.
