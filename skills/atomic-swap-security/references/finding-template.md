# Finding & Report Templates

## Severity rubric (apply consistently)

| Sev | Criteria |
|-----|----------|
| **CRITICAL** | Direct principal theft or permanent unfair lock of counterparty funds by a realistic attacker |
| **HIGH** | Broken atomicity under race/timeout; secret leakage enabling theft; verifyLock bypass; nonce reuse key leak |
| **MED** | Griefing, DoS, weak peer auth without immediate theft, oracle issues, missing defense-in-depth with exploit path |
| **LOW** | Hardening, privacy, coding hygiene, unlikely exploit |
| **INFO** | Spec mismatch, missing tests, documentation |

If exploit requires only **malicious peer + public chain**, do not downgrade because “users are honest.”

---

## Single finding template

```markdown
### [ID] Title (one line, imperative problem statement)

- **Severity:** CRITICAL | HIGH | MED | LOW | INFO
- **CWE / class:** (optional) e.g. CWE-311 Missing Encryption, atomicity, auth
- **Location:** `path/file.ext:line` (function `name`) — add related sites
- **Status:** open | fixed | accepted risk

#### Description
What the code/protocol does wrong. 2–6 sentences. No speculation without evidence.

#### Impact
Who loses what (Alice/Bob/third party). Atomicity failure mode in plain language.

#### Preconditions
Attacker capabilities required (peer, disk, RPC, network).

#### Exploit sketch
Step-by-step. Prefer concrete field/message names from the code.

#### Evidence
Quote or paraphrase the vulnerable check (or missing check). Link tests if any.

#### Remediation
Specific fix. Prefer invariant language (“reject if…”, “encrypt with…”, “compare wall-clock…”).

#### Validation
How to prove the fix: test name, manual scenario, or invariant check.
```

IDs: `C1`, `H1`, `M1`, `L1`, `I1`… or `SWAP-001`.

---

## Full audit report template

```markdown
# Atomic Swap Security Audit — [component / commit / date]

## Executive summary
- Scope:
- Method: checklist sections A–L (note skips)
- Result counts: Critical X / High Y / Med Z / Low W / Info V
- Top risks (3 bullets max)

## System overview
- Roles, chains, curves, who generates `t`
- Lock ordering diagram (happy + refund)
- Trust assumptions

## Coverage
| Area | Result |
|------|--------|
| Crypto adaptor/DLEQ/MuSig2 | |
| Timelock | |
| State machine | |
| P2P / RPC | |
| Secrets at rest | |
| Chain clients (list) | |
| Tests reviewed | |

## Findings
### Critical
...
### High
...
### Medium
...
### Low / Info
...

## Positive observations
(What is done correctly — 2–5 bullets; avoids pure negativity bias)

## Residual risk & out of scope
- Not reviewed: …
- Accepted risks: …
- Recommended follow-ups: …

## Appendix
- Checklist scorecard (PASS/FAIL/N/A counts)
- Commands / commit hash / build notes
```

---

## Diff / PR review (short form)

When scope is a small diff:

```markdown
## Swap security review — [branch/PR]

### Scope
Files / behaviors touched.

### Atomicity impact
Does this change lock, claim, refund, extract, DLEQ, or nonce paths? Y/N — explain.

### Findings
(Use single-finding template; empty → “No issues found in scoped diff; residual …”)

### Test gaps
What should be added before merge.
```

---

## Language rules

- Prefer **impact verbs**: steals, freezes, forges, leaks, bypasses
- Avoid **vague**: “might be problematic”, “consider improving” without severity
- Separate **bug** (wrong behavior) from **hardening** (defense-in-depth)
- If incomplete review: say **UNKNOWN**, not PASS
