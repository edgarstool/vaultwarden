"""Minimal semantic version and version-range parsing (stdlib only)."""

import re

_VERSION_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)

_COMPARATOR_RE = re.compile(r"(>=|<=|>|<|=)?\s*([0-9][^\s,]*)")

_SUPPORTED_OPS = (">=", "<=", ">", "<", "=")


def parse_version(text: str) -> tuple:
    """Parse a semver string, returning (major, minor, patch, prerelease).

    Raises ValueError if the string is not valid semver.
    """
    if not isinstance(text, str):
        raise ValueError(f"version must be a string, got {type(text).__name__}")
    match = _VERSION_RE.match(text.strip())
    if not match:
        raise ValueError(f"invalid semantic version: {text!r}")
    major, minor, patch, prerelease, _build = match.groups()
    pre = tuple(prerelease.split(".")) if prerelease else ()
    return (int(major), int(minor), int(patch), pre)


def parse_range(text: str) -> tuple:
    """Parse a range string such as '>=1.33.0 <2.0.0' into ((op, version), ...).

    Comparators use the operators >=, >, <, <=, = (a bare version means '=')
    and are conjoined by spaces and/or commas. Raises ValueError on invalid
    input.
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError(f"version range must be a non-empty string, got {text!r}")
    comparators = []
    end = 0
    for match in _COMPARATOR_RE.finditer(text):
        if text[end:match.start()].strip(" ,\t"):
            raise ValueError(f"invalid version range: {text!r}")
        op, version = match.groups()
        comparators.append((op or "=", parse_version(version)))
        end = match.end()
    if text[end:].strip(" ,\t"):
        raise ValueError(f"invalid version range: {text!r}")
    if not comparators:
        raise ValueError(f"version range has no comparators: {text!r}")
    return tuple(comparators)


def _compare_prerelease(a: tuple, b: tuple) -> int:
    """Compare prerelease identifier tuples per semver precedence rules."""
    if not a and not b:
        return 0
    if not a:
        return 1  # a normal release ranks above its prereleases
    if not b:
        return -1
    for x, y in zip(a, b):
        if x == y:
            continue
        x_numeric, y_numeric = x.isdigit(), y.isdigit()
        if x_numeric and y_numeric:
            return -1 if int(x) < int(y) else 1
        if x_numeric:
            return -1  # numeric identifiers rank below alphanumeric ones
        if y_numeric:
            return 1
        return -1 if x < y else 1
    return (len(a) > len(b)) - (len(a) < len(b))


def compare_versions(a: tuple, b: tuple) -> int:
    """Compare two parsed versions, returning -1, 0, or 1.

    Build metadata is ignored, per the semver spec.
    """
    for i in range(3):
        if a[i] != b[i]:
            return -1 if a[i] < b[i] else 1
    return _compare_prerelease(a[3], b[3])


_OPERATORS = {
    ">=": lambda c: c >= 0,
    "<=": lambda c: c <= 0,
    ">": lambda c: c > 0,
    "<": lambda c: c < 0,
    "=": lambda c: c == 0,
}


def satisfies(version, comparators: tuple) -> bool:
    """Return True if *version* satisfies every comparator (conjunction).

    *version* may be a semver string or a tuple from parse_version();
    *comparators* is the tuple returned by parse_range().
    """
    parsed = parse_version(version) if isinstance(version, str) else version
    for op, target in comparators:
        if op not in _SUPPORTED_OPS:
            raise ValueError(f"unsupported comparator operator: {op!r}")
        if not _OPERATORS[op](compare_versions(parsed, target)):
            return False
    return True
