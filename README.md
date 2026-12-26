# Jagadish-rattle-adoption-readiness-lab

By Aventure Cloud

## Adoption Readiness: Demos Argue for a Pilot, Limits Decide Against Production

A fictional NorthHarvest team reviews a research-preview verified language
three ways: an offline contract pilot on a matching machine, a production
pricing service facing untrusted input, and a trial on the wrong platform.
The review encodes the reported preview constraints as data — research
preview, not maintained, not audited, known holes, x86-64 Linux with AVX2
only, no glibc, no package registry, a Bazel monorepo bootstrap of roughly
4–6 hours on 12 cores with 32 GiB, a first build needing 16 GiB and about
10 GB of disk, with gcc, Bazelisk, and rustup in the toolchain — and applies
hard blockers that cap the verdict no matter how strong the demos look.

All data is fictional and offline. Standard library only; no keys, no live
services, nothing is contacted or changed.

## Run it

```bash
python3 scripts/demo.py
python3 scripts/eval_gate.py
uv run --with pytest python -m pytest -q
```

## Layout

- `adoption_readiness/core.py` — tool profile, platform check, bootstrap
  estimate, hard blockers, capped verdicts, gate
- `tests/test_core.py` — the test suite
- `scripts/demo.py` — runnable demonstration
- `scripts/eval_gate.py` — evaluation gate (prints PASS only when every check holds)

## Honest limits

A deterministic teaching simulation, not Rattle and not an installation.
The constraint numbers are reported research-preview figures supplied as
data, not measurements taken here. Real adoption also needs legal,
security, hiring, and support review, and a mature-tool profile in the
tests shows the verdicts are about this preview state, not about verified
languages in general.
