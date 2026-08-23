"""Parse a pre-commit hook entry into a wrapper and the command it runs.

Used by ``tests/test_tooling_config.py``, which has to answer "what does
this hook ACTUALLY run" about a config string before it can say which
tier a commit or a push is really gated by.

WHY IT PARSES INSTEAD OF SEARCHING. The caller used to scan the raw entry
for substrings. A reviewer measured what that admits: an entry that names
the expected program inside a QUOTED argument satisfies every substring
assertion while the program actually executed is a different one. The
mention is in the string; the carrier is not. So the entry is split the
way a shell would split it and read positionally.

``shlex.split`` gives the argv a shell would produce, so a quoted argument
is one token and cannot be mistaken for a program name or a separator.
"""

from __future__ import annotations

import re
import shlex


def split_wrapper(entry: str) -> tuple[list[str] | None, list[str]]:
    """Split a hook entry into ``(wrapper argv or None, command argv)``.

    Parameters
    ----------
    entry : str
        The ``entry:`` value of a local pre-commit hook.

    Returns
    -------
    tuple of (list of str or None, list of str)
        The tokens before the first bare ``--`` and the tokens after it.
        When the entry carries no bare ``--`` it is unwrapped, and the
        wrapper is ``None`` with the whole argv as the command.

    Examples
    --------
    >>> split_wrapper("pytest")
    (None, ['pytest'])
    >>> split_wrapper("python r.py guard --label x -- pytest -q")
    (['python', 'r.py', 'guard', '--label', 'x'], ['pytest', '-q'])
    """
    argv = shlex.split(entry)
    if "--" not in argv:
        return None, argv
    cut = argv.index("--")
    return argv[:cut], argv[cut + 1 :]


_INTERPRETER = re.compile(r"python[0-9.]*(\.exe)?", re.IGNORECASE)
"""A CPython executable NAME, with no directory part and either separator.

Matched against the last component of argv[0] after splitting on BOTH
separators, so the same string is read identically on Windows and POSIX.
"""


def marker_expression(argv: list[str]) -> str:
    """The marker selection a pytest argv actually runs under.

    Parameters
    ----------
    argv : list of str
        A pytest command line, from :func:`split_wrapper`.

    Returns
    -------
    str
        The value of the single ``-m`` option.

    Raises
    ------
    AssertionError
        When there is no ``-m``, when one carries no value, or when there
        is MORE THAN ONE. pytest honors the LAST of several, and a reader
        of the config sees the first, so the two disagree exactly where a
        guard built on this would report on a tier the hook does not run.
        The ambiguity is refused rather than resolved, because a config
        with two selections is a mistake whichever one wins.

    Examples
    --------
    >>> marker_expression(["pytest", "-m", "not slow", "-q"])
    'not slow'
    """
    # `python -m pytest -m "fast"` carries TWO `-m` tokens and only the
    # second is a marker selection; the first names the module the
    # INTERPRETER runs. Counting both false-fired the ambiguity refusal on
    # an ordinary command line. Latent when this reads a bare `pytest`
    # entry, and not latent for any caller that passes a full argv.
    #
    # THE SPLIT IS DONE HERE AND NOT BY `pathlib`, because `pathlib` is
    # PLATFORM-DEPENDENT and this reader is handed paths written on the
    # other platform. `Path(r"C:\repo\.venv\Scripts\python.exe").stem` is
    # `python` on Windows and the WHOLE STRING on POSIX, where a backslash
    # is an ordinary character, so the interpreter went unrecognized, the
    # `-m` was not stripped, and CI refused an ordinary command line that
    # passed on the author's machine. Red on every CI run from `ad0698b`
    # to `58709f3` while three lanes' local suites were green.
    name = re.split(r"[\\/]", argv[0])[-1]
    if argv[:2] == [argv[0], "-m"] and _INTERPRETER.fullmatch(name):
        argv = argv[2:]
    positions = [i for i, token in enumerate(argv) if token == "-m"]
    assert positions, (
        f"the command {argv!r} carries no `-m` selection, so there is no "
        f"expression to measure a tier with. A tier is DEFINED by its "
        f"selection; restore it."
    )
    assert len(positions) == 1, (
        f"the command {argv!r} carries {len(positions)} `-m` options. pytest "
        f"honors the LAST and a reader sees the first, so a guard reading "
        f"this would measure a tier the hook does not run. Write one "
        f"selection, combining the terms with `and` or `or`."
    )
    index = positions[0]
    assert index + 1 < len(argv), (
        f"the command {argv!r} ends with `-m` and no expression after it."
    )
    return argv[index + 1]
