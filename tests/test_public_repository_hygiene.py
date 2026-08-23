"""What a PUBLIC repository must never be carrying, asserted against git.

Usage example (TDD anchor)::

    offenders = [path for path in _tracked() if _looks_like_a_session_document(path)]
    assert not offenders

Three facts, all of them about the index rather than about anyone's
machine, so this module gives the same answer on a developer's box and on
CI:

- no tracked file matches a session-document shape. Working notes,
  handoffs, forward prompts, plan entries, audit reports and session logs
  belong to whatever holds them outside this repository, and they are the
  material most likely to name a person, an employer or an unreleased
  decision. This used to be structurally impossible because one gitignore
  literal covered the only location they could be in; it stopped being
  impossible the moment that location became configurable, so it is
  asserted here instead of assumed;
- ``_private/`` is ignored BY THE COMMITTED ``.gitignore`` and not merely
  by whatever ignore source happens to be effective. That directory is
  where proprietary and employer-origin material stages locally, and
  CLAUDE.md's rule that such material never enters this repository in any
  form rests on that one committed line. A personal ``.git/info/exclude``
  or a global ``core.excludesFile`` would keep the working tree looking
  correct for the person who has it while every clone lost the
  protection;
- no tracked file carries a machine-absolute path. A hard-coded personal
  path publishes one machine's layout, names its user, and is wrong on
  every other clone.

Nothing here skips. Each test reads the git index and the tracked tree,
never the ambient environment, so a developer's unexported variable is
never mistaken for a repository defect and CI exercises exactly what a
laptop does.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from conftest import child_env  # tests/ is on sys.path under pytest prepend mode

_REPO = Path(__file__).resolve().parents[1]

#: Path fragments that identify a session document. KEPT AS MEASURED, and
#: the specific shapes are the point rather than an accident of history:
#: they are what refuses a stray handoff, forward prompt, plan entry or
#: audit report that gets copied back into the tree. Keeping them costs
#: nothing and each one is a shape this workspace has actually written.
_SESSION_SHAPES = (
    "NEXT_SESSION.md",
    "handoffs/HANDOFF_",
    "plan/ITC-",
    "progress/",
    "inbox/",
    "CANDIDATE_",
    "_log.md",
)

#: Machine-absolute path forms. Drive-letter (C:\WORK, C:/Users), the
#: MSYS form a bash transcript carries (/c/WORK), and a POSIX home (~/).
_ABSOLUTE_PATH = re.compile(
    r"(?:[A-Za-z]:[\\/](?:WORK|Users|home)[\\/])"
    r"|(?:(?<![\w/])/[a-z]/(?:WORK|Users)/)"
    r"|(?:(?<![\w`])~/[A-Za-z])",
    re.IGNORECASE,
)

#: Binary-ish suffixes the machine-path sweep skips. Everything else
#: tracked is scanned, so a new text format is covered by default rather
#: than by remembering to add it.
_BINARY_SUFFIXES = {
    ".ico",
    ".jpeg",
    ".jpg",
    ".pdf",
    ".png",
    ".svg",
    ".woff",
    ".woff2",
    ".zip",
}


def _tracked() -> list[str]:
    """Every path git tracks in this repository."""
    done = subprocess.run(
        ["git", "ls-files"],
        cwd=_REPO,
        capture_output=True,
        text=True,
        check=True,
        env=child_env(),
    )
    return done.stdout.splitlines()


def test_no_session_document_is_tracked() -> None:
    """The "never committed" guarantee, asserted against the index.

    It used to rest on one gitignore literal covering the only place these
    documents could be. Once the location became configurable, nothing
    structural stopped a document from being copied back in and committed,
    so the guarantee is asserted here against the index rather than
    against the filesystem.
    """
    offenders = sorted(
        {path for path in _tracked() for shape in _SESSION_SHAPES if shape in path}
    )
    assert not offenders, (
        f"These tracked files look like session documents: {offenders}. Session "
        f"documents are working material and are never committed to this "
        f"repository, which is public. Remove them from the index."
    )


def test_private_stays_gitignored_by_the_committed_gitignore() -> None:
    """`_private/` is where proprietary material stages, so this is enforcement.

    Asserted against ``.gitignore`` by name, not merely against effective
    ignore status: a personal ``.git/info/exclude`` or a global
    ``core.excludesFile`` would otherwise mask the loss of the committed
    entry for every clone, which is the enforcement CLAUDE.md cites.
    """
    done = subprocess.run(
        ["git", "check-ignore", "-v", "_private/probe.md"],
        cwd=_REPO,
        capture_output=True,
        text=True,
        env=child_env(),
    )
    assert done.returncode == 0, (
        "_private/ is no longer git-ignored, so the directory that stages "
        "proprietary and employer-origin material locally can be committed. "
        "Restore the _private/ entry in .gitignore."
    )
    assert done.stdout.startswith(".gitignore:"), (
        f"_private/ is ignored, but by {done.stdout.strip()!r} rather than by "
        f"the committed .gitignore, so a clone would not inherit it. Restore "
        f"the _private/ entry in .gitignore."
    )


def test_no_committed_file_carries_a_machine_absolute_path() -> None:
    """A public repository must not publish one machine's layout.

    A hard-coded personal path names its user, publishes a directory
    structure, and is wrong on every clone. That is the stated reason this
    repository locates anything outside itself through an environment
    variable, so a literal that reappears should fail here rather than
    ship. The sweep covers every tracked text file, including the SRS
    sources, and recognizes the drive-letter, MSYS and POSIX-home forms.
    """
    offenders: list[str] = []
    for path in _tracked():
        full = _REPO / path
        if full.suffix.lower() in _BINARY_SUFFIXES or not full.is_file():
            continue
        for lineno, line in enumerate(
            full.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1
        ):
            if _ABSOLUTE_PATH.search(line):
                offenders.append(f"{path}:{lineno}")
    assert not offenders, (
        f"These committed lines carry a machine-absolute path: {offenders}. This "
        f"repository is public; locate the target through an environment "
        f"variable instead, as CLAUDE.md requires."
    )
