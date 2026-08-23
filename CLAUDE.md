# ITACA development workspace

## Identity

ITACA, Integrated Toolkit for Aerospace Computation and Analysis. Public
Python library (MIT) for rigorous engineering data management, analysis,
and computation. Author and sole decision maker: Geovana Neves. Import
convention: `import itaca as itc`. Tagline: From data to wisdom.

## Authority chain

1. `docs/srs/` is the authoritative specification (document 0.2.14,
   2026-08-11; baseline 0.1.0 was the first workspace-tracked
   version). The SRS describes desired
   behavior; code is verified against the SRS, and the SRS is changed only
   when a requirement itself is wrong or ambiguous, with the revision
   history and Chapter 11 updated together.
2. `docs/DECISIONS.md` records why. Frozen entries, append-only,
   supersede rather than edit; the current DD range lives in the file.
3. `docs/OPEN_QUESTIONS.md` records design questions and resolutions,
   append-only. New questions are appended as they arise.
4. The research workspace thread (`AeropropulsiveResearch/threads/itaca/`)
   holds the DLV-008 snapshot of this baseline; from now on this
   repository is the living home of the SRS and companions.

Canonical terms (supersede any older material): equation files are
`.itceq`; string derivation is `db.compute`; `Processor` is a
`typing.Protocol`; the figure wrapper is `ItcFigure`; expression parsing
uses the stdlib `ast` module; uncertainty has two components (systematic
and random); releases are incremental (M0 to M3 as v0.1.0 to v0.4.0).

## Gate before coding draft requirements

REQ-98 and REQ-99 were validated by Geovana at the M0 Phase 4
checkpoint (2026-07-21, SRS document 0.1.1) and are stable; the
smooth and diff row of REQ-98 remains provisional pending OQ-18
(revisit during v0.2.0). REQ-101 (condition-dependent axes) was
validated as written by Geovana (2026-07-23, ultraplan Batch A,
Q-003) and promoted from draft to stable in the SRS (reqbox and
revision history); its specification is frozen and it is implemented
fully in M1 phase B2.
REQ-104, REQ-105, and REQ-106 entered as draft with ids confirmed by
Geovana (Q-002); their code is unblocked in the M1 windows. Do not
freeze draft implementations without her confirmation; everything
tagged stable may proceed.

## Development rules (non-negotiable)

* TDD: usage example first, then failing tests, then minimal
  implementation, then refactor. Pull requests without tests are
  rejected regardless of correctness.
* Coverage at or above 90 percent, hard CI gate (`pytest-cov`).
* Every package imports only NumPy and the standard library, except
  `io/` and `utils/`, which may import pandas lazily (REQ-05, REQ-84).
  No xarray, dask, or pandas anywhere else, enforced by a ruff
  import-policy rule and a guard test. REQ-82 was amended to this
  exception-list form on 2026-07-27 (DD-33); it previously named
  `core/`, `ops/`, and `uncertainty/`, which was narrower than what CI
  enforced. Both halves of the enforcement discover packages rather
  than enumerate them, so a package added later is restricted by
  default and an exemption is a deliberate act.
* Every operation returns a new object and records itself in History
  (REQ-18), and declares its UncFrame effect (REQ-98). Arrays are
  read-only (`writeable=False`, REQ-102).
* Type hints everywhere public; `mypy --strict` on the public API.
  NumPy-format docstrings with Parameters, Returns, Raises, Examples.
* Lint and format with ruff (`ruff check`, `ruff format`). Conventional
  Commits. `CHANGELOG.md` updated with every public API change.
* Error messages carry three parts: object involved, operation
  attempted, suggested fix. All exceptions derive from `ITACAError`.
* English everywhere in artifacts, American English with Z. Conversation
  with Geovana may be in Portuguese; every artifact is English.
* Never use em dashes or en dashes anywhere, in any file. No exceptions.
* Example and test data are synthetic or publicly licensed with stated
  provenance. Employer-origin or proprietary data never enter this
  repository, in any form. `_private/` is gitignored for local staging;
  see "What this repository must never be carrying" below.

## What this repository must never be carrying (adopted 2026-07-27)

This repository is public, so two classes of content are refused
outright, and both are refused by a test rather than by a convention.

**Working material is never committed.** Session notes, handoffs,
forward prompts, working plan entries, audit reports and session logs
belong wherever they are kept and not here. Working decision notes are
drafts and candidates; `docs/DECISIONS.md` is not one of them and stays
committed here, as the authority chain says.

**Proprietary and employer-origin material is never committed, in any
form.** `_private/` is the only place it may sit locally, and it is
excluded by the committed `.gitignore` specifically, so a clone inherits
the exclusion rather than depending on whoever set up the machine.

**No tracked file carries a machine-absolute path.** A hard-coded
personal path publishes one machine's layout, names its user, and is
wrong on every other clone. That is why anything this repository needs
from outside itself is located through an environment variable and never
through a literal in a versioned file.

`tests/test_public_repository_hygiene.py` is the mechanism for all
three: it refuses a tracked path matching a working-document shape,
refuses a `_private/` exclusion that comes from anything other than the
committed `.gitignore`, and sweeps every tracked text file for the
drive-letter, MSYS and POSIX-home forms of an absolute path.

The identifier rules are separate and stronger, and they run at two
boundaries rather than one: `tests/identifiers.py` holds the rule,
`tests/test_house_style.py` applies it to every file git knows about,
and `tests/test_release_integrity.py` applies it to the built wheel and
sdist, because what ships is a question only the archive can answer.

## Incidents (adopted 2026-07-23)

A defect is fixed at its **structural cause on its first occurrence**,
not on its second. The fix is not complete until it carries a guard
that makes recurrence impossible and the evidence that the guard
blocks the original failure when re-run.

Two consequences follow and both are load-bearing. **Documentation is
not a guard**: a rule written down and enforced by whoever happens to
read the diff is enforced by nobody. And **a guard is not proven until
it has been made to fail on the case it exists to catch**: every checker
under `tools/` ships with a mutation companion beside it for that
reason, and the tests that run them read the companion's own accounting
line rather than its exit code, because a run that examined nothing
exits zero exactly as a clean one does.

Whether a defect blocks release is the author's call. No new work ships
on top of a defect whose structural cause is still unfixed.

## What Claude should do here

* Follow the SRS requirement by requirement; cite REQ, DD, and OQ ids in
  commits and pull request descriptions where they apply.
* Flag any design decision that breaks immutability, provenance, the
  NumPy-only rule, or the minimal API principle, instead of implementing
  it silently.
* Prefer `itc.load` dict mode in production examples (most traceable).
* Keep expression operators isolated and independently testable, with
  property-based tests (Hypothesis) for every math kernel contract.
* When the SRS and this file disagree, the SRS wins; report the
  discrepancy to Geovana rather than patching either silently.
* Update `docs/srs/` (revision history plus Chapter 11) together with any
  requirement change; requirement evolution is monitored from the 0.1.0
  baseline onward.

## Current milestone

M1, release v0.2.0 "Analysis Core, computation complete" (SRS
Chapter 10 as re-baselined 2026-07-23; docs/M1_EXECUTION_PLAN.md is
the approved plan). In scope: ops (expand, concat, interpolate,
average, integrate, smooth, diff, fitmodel, fitvalue), axes base with
condition-dependent frames (REQ-38/100/101), pipeline and .itc_pipe
(REQ-53..55), processor infrastructure (REQ-45..48), no-default
sentinel (REQ-105), accessors (REQ-106), dev-only uncertainties
oracle (DD-25). Stretch scope (same week or fast v0.2.1): options
registry (REQ-104), plot core, WT builtins, statistics and compare.
v0.1.0 shipped 2026-07-22 (PyPI and Zenodo).

A question that gates work in more than one project is raised to the
author and routed by her. It has no pointer here by design: a path into
another repository's layout is exactly what this repository does not
depend on.
