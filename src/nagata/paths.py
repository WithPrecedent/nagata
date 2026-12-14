"""Functions that keep file names and paths safe to write to.

A name that comes from data or settings (such as the name of a table or of a
run) can hold characters that a file system refuses, or parts (such as
"..") that would write outside of the folder it is meant for. These
functions make such a name safe, or refuse it.

Contents:
    safe_filename: returns a name that is safe to use as one part of a path.
    safe_path: joins a name to a folder, checking that it stays inside it.
    _UNSAFE_SEGMENT: characters that are forbidden or unsafe in one part of
        a path.

"""

from __future__ import annotations

import pathlib
import re

# Characters forbidden or unsafe in a single path segment.
_UNSAFE_SEGMENT: re.Pattern[str] = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def safe_filename(name: str, fallback: str = 'file') -> str:
    """Returns a single safe path segment derived from `name`.

    Args:
        name: raw filename or label.
        fallback: name to use if nothing safe remains. Defaults to "file".

    Returns:
        A sanitized single-segment filename without path separators or drive
            prefixes.

    """
    cleaned = _UNSAFE_SEGMENT.sub('_', str(name)).strip(' .')
    if not cleaned or cleaned in {'.', '..'}:
        return fallback
    return cleaned


def safe_path(
    base: pathlib.Path | str,
    name: pathlib.Path | str) -> pathlib.Path:
    """Returns `base / name`, verifying that it stays inside `base`.

    Args:
        base: directory that the resulting path must stay inside.
        name: relative path or filename under `base`.

    Raises:
        ValueError: if `name` is empty, absolute, contains a Windows drive
            or backslash traversal, or resolves outside `base`.

    Returns:
        The joined path inside `base`.

    """
    text = str(name)
    if not text or text in {'.', '..'}:
        message = f'invalid file name {name!r}'
        raise ValueError(message)
    root = pathlib.Path(base).resolve()
    candidate = pathlib.Path(text)
    if candidate.is_absolute() or candidate.drive:
        message = f'path {name!r} escapes {root}'
        raise ValueError(message)
    joined = (root / candidate).resolve()
    try:
        joined.relative_to(root)
    except ValueError as error:
        message = f'path {name!r} escapes {root}'
        raise ValueError(message) from error
    return pathlib.Path(base) / candidate
