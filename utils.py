"""Utilities for formatting and parsing ASCII-only personal names."""

import re

_NAME_RE = re.compile(r"[A-Za-z]+(?:[ \-'][A-Za-z]+)*")


def _validate_name(name: str, label: str) -> str:
    """Validate and normalize one name part; return the cleaned value."""
    if not isinstance(name, str):
        raise TypeError(f"{label} must be a string")
    name = re.sub(r" +", " ", name.strip())
    if not name:
        raise ValueError(f"{label} must not be empty")
    if not _NAME_RE.fullmatch(name):
        raise ValueError(
            f"{label} must start and end with a letter and contain only "
            "letters, single spaces, hyphens, or apostrophes"
        )
    return name


def format_name(first: str, last: str) -> str:
    """Return a formatted full name as 'First Last'.

    Strips surrounding whitespace, collapses internal spaces, and applies
    title-case. Note: title() normalizes casing ('MacDonald' → 'Macdonald')
    and capitalizes after apostrophes ('o'brien' → 'O'Brien').
    Only ASCII letters are supported; accented characters raise ValueError.

    Args:
        first: The first name. Must start and end with a letter; may contain
            letters, single spaces, hyphens, or apostrophes.
        last: The last name. Same constraints as first.

    Returns:
        A title-cased string in the format "First Last".

    Raises:
        TypeError: If either argument is not a string.
        ValueError: If either name is empty or contains invalid characters.

    Example:
        >>> format_name("john", "doe")
        'John Doe'
    """
    first = _validate_name(first, "first")
    last = _validate_name(last, "last")
    return f"{first.title()} {last.title()}"


def get_initials(first: str, last: str) -> str:
    """Return the initials of a name as 'F.L.'.

    Uses only the first character of each name argument; compound first names
    like 'Mary Jane' produce 'M.D.', not 'M.J.D.'.

    Args:
        first: The first name. Must start and end with a letter; may contain
            letters, single spaces, hyphens, or apostrophes.
        last: The last name. Same constraints as first.

    Returns:
        A string of the form "F.L." using the uppercased first characters.

    Raises:
        TypeError: If either argument is not a string.
        ValueError: If either name is empty or contains invalid characters.

    Example:
        >>> get_initials("John", "Doe")
        'J.D.'
    """
    first = _validate_name(first, "first")
    last = _validate_name(last, "last")
    return f"{first[0].upper()}.{last[0].upper()}."
