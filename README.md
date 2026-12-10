# nova-ndd

> **NDD — Nova-Driven Development**: turn an unspoken volition into a governable, auditable intent chain.

**English** | [简体中文](README_zh.md)

[![PyPI version](https://img.shields.io/pypi/v/nova-ndd?color=blue&label=PyPI)](https://pypi.org/project/nova-ndd/)
[![Python Version](https://img.shields.io/pypi/pyversions/nova-ndd)](https://pypi.org/project/nova-ndd/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

> **Where it fits**: **NDD = volition** · IDD (`nova-idd`) = task · CDD (`nova-gui`) = rules ·
> `pyside-orbit` = pixels. NDD is the governance core that decides whether a volition may become an action.

## What this is

`nova-ndd` is the **governance core** of the NDD paradigm, not a BCI decoder and not a GUI shell:

```
L0 signal → IntentVector → IntentStack → L4 GATE-4 → WORM audit chain → L3 execution
```

Human volition is decoded into an `IntentVector`; `IntentStack` disambiguates consecutive thoughts;
**L4 (`GATE-4`) is the only authority** that may decide what happens; every decision is written to a
hash-chained, write-once audit log; L3 may execute only with a valid verdict.

The single source of law is
[`docs/NDD-企业级旗舰版终极落地方案.md`](docs/NDD-企业级旗舰版终极落地方案.md) (V3.0 Ultimate).
Two earlier proposals are preserved there as historical documents.

## Design law (V3.0)

| Item | Rule |
| :--- | :--- |
| Naming | **NDD** is the paradigm; `MDD-Studio` is a product name, not a second paradigm |
| Risk tiers | `R0` read-only · `R1` reversible write · `R2` impactful · `R3` irreversible |
| Gate rules | `G1`–`G8`, short-circuit top-down, **no weighted averaging** |
| Decisions | `AUTO` · `CONFIRM` · `PROPOSAL` · `BLOCK` |
| Governance isolation | `IntentVector` has **zero** governance fields; `GateVerdict` is L4-only and bound to the intent digest |
| No bypass | R3 is always `BLOCK`; execution re-verifies against the audit chain, not the passed object |
| Audit | SQLite `BEFORE UPDATE/DELETE` triggers (WORM) + SHA-256 hash chain + `verify()` |
| Dependencies | **Zero third-party runtime dependencies**; pure Python, headless CI friendly |

`G` prefixes gate rules and `R` prefixes risk tiers — the two numbering schemes were conflated in
the earlier proposals and are now separated.

## Install

```bash
pip install nova-ndd                 # pure-Python governance core
pip install -e ".[dev]"              # pytest / ruff / mypy
pip install -e ".[gui]"              # optional L5 feedback (PySide6>=6.12.0)
```

> The Qt runtime belongs to `pyside-orbit`. This package does **not** import PySide6, openai,
> or any network client at runtime.

## Quick start

```bash
python -m nova_ndd.main              # offline full-chain demo
python -m nova_ndd.cli gate-check    # G1–G8 rule-chain smoke
python src/nova_ndd/main.py          # direct script mode (no package context / PYTHONPATH)
nova-ndd demo                        # same demo via console script
nova-ndd gate-check                  # G1–G8 smoke test
nova-ndd law-check                   # law-source / code enumeration check
nova-ndd verify path/to/audit.db     # verify a WORM audit chain
```

```python
from nova_ndd import AuditChain, ExecutionGuard, Gate4, new_intent

chain = AuditChain()
gate = Gate4(chain)
guard = ExecutionGuard(chain)

intent = new_intent(action="read.log")
verdict = gate.evaluate(intent)          # G8 / AUTO / R0, written to the audit chain
guard.authorize(intent, verdict)         # re-verifies digest + authoritative audit record
print(verdict.rule_id, verdict.decision.value, chain.verify())
chain.close()
```

`db.drop` (R3) is always blocked; `deploy.prod` requires human confirmation; low-confidence
intents become proposals that never execute.

## Quality gates

```bash
python scripts/check_all.py           # 23 authority checks + full pytest
python scripts/check_all.py --fast    # pre-commit early-failure path
ruff check src tests scripts
mypy src/nova_ndd                     # strict
```

`check_all` parses the law document and compares `G1`–`G8` / `R0`–`R3` / the four decisions
against the code enums — the law chain cannot silently drift.

## Scope

**In**: IntentVector / Boundary / GateVerdict, IntentStack, GATE-4, WORM audit chain, mock signal
source, disconnect fallback to IDD, integration registry, CLI, tests and gates.

**Out** (P1+): real EEG/EMG hardware, personal neural calibration, PostgreSQL/Merkle anchoring,
`nova-gate` service, agent execution, auto-rewriting sibling repositories. Repositories that are
not chartered (`nova-agentic`, `nova-orbit`, `NovaOS`) are registered as reserved and may never
become dependencies.

## Version note

`0.1.0` was the historical desktop scaffold. `0.2.0` (2026-12-09) was the first NDD
governance-core release, published to PyPI with tag `v0.2.0`. **`0.3.0` is the current version**;
it was chosen by the maintainer over the intermediate `0.2.1`, which was never published.
The version is read from `src/nova_ndd/__about__.py` via `setuptools.dynamic` (single source of truth).

> **Known issue in the published 0.2.0 artifact**: its wheel/sdist still embeds
> `__version__ = "0.1.0"` (only the static `pyproject` version had been bumped).
> PyPI does not allow re-uploading the same version, so a new version was required.
> The working tree has been corrected and the publishing decision belongs to the maintainer.

Measured for 0.3.0: pytest 98 passed · ruff clean · mypy strict 17 files clean · `check_all` 23/23.

## License

MIT License. See [LICENSE](LICENSE).
