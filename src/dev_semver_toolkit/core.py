"""Semantic Versioning 2.0 parsing, comparison, and range evaluation."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

SEMVER_RE = re.compile(
    r"^v?(\d+)\.(\d+)\.(\d+)"
    r"(?:-([0-9A-Za-z.-]+))?"
    r"(?:\+([0-9A-Za-z.-]+))?$"
)


@dataclass(frozen=True, slots=True)
class Version:
    major: int
    minor: int
    patch: int
    prerelease: tuple = field(default_factory=tuple)
    build: str = ""

    def __str__(self):
        text = f"{self.major}.{self.minor}.{self.patch}"
        if self.prerelease:
            text += "-" + ".".join(str(p) for p in self.prerelease)
        if self.build:
            text += "+" + self.build
        return text

    def core(self):
        return (self.major, self.minor, self.patch)

    def compare(self, other):
        if self.core() != other.core():
            return -1 if self.core() < other.core() else 1
        if not self.prerelease and not other.prerelease:
            return 0
        if not self.prerelease:
            return 1
        if not other.prerelease:
            return -1
        for left, right in zip(self.prerelease, other.prerelease, strict=False):
            if left == right:
                continue
            if isinstance(left, int) and isinstance(right, int):
                return -1 if left < right else 1
            if isinstance(left, int):
                return -1
            if isinstance(right, int):
                return 1
            return -1 if str(left) < str(right) else 1
        if len(self.prerelease) != len(other.prerelease):
            return -1 if len(self.prerelease) < len(other.prerelease) else 1
        return 0


def parse_version(text):
    match = SEMVER_RE.match(str(text).strip())
    if not match:
        raise ValueError(f"invalid semver: {text}")
    prerelease = []
    if match.group(4):
        for piece in match.group(4).split("."):
            prerelease.append(int(piece) if piece.isdigit() else piece)
    return Version(
        int(match.group(1)),
        int(match.group(2)),
        int(match.group(3)),
        tuple(prerelease),
        match.group(5) or "",
    )


def compare_versions(a, b):
    return parse_version(a).compare(parse_version(b))


def bump(version, kind):
    parsed = parse_version(version)
    if kind == "major":
        return f"{parsed.major + 1}.0.0"
    if kind == "minor":
        return f"{parsed.major}.{parsed.minor + 1}.0"
    if kind == "patch":
        return f"{parsed.major}.{parsed.minor}.{parsed.patch + 1}"
    raise ValueError(f"unknown bump kind: {kind}")


def _satisfies_one(version, comparator):
    comparator = comparator.strip()
    if comparator in {"", "*", "x", "X"}:
        return True
    if comparator.startswith("^"):
        base = parse_version(comparator[1:])
        if version.compare(base) < 0:
            return False
        if base.major > 0:
            return version.major == base.major
        if base.minor > 0:
            return version.major == 0 and version.minor == base.minor
        return version.core() == base.core()
    if comparator.startswith("~"):
        base = parse_version(comparator[1:])
        return (
            version.compare(base) >= 0
            and version.major == base.major
            and version.minor == base.minor
        )
    for op in (">=", "<=", ">", "<", "="):
        if comparator.startswith(op):
            target = parse_version(comparator[len(op) :])
            cmp_result = version.compare(target)
            return {
                ">=": cmp_result >= 0,
                "<=": cmp_result <= 0,
                ">": cmp_result > 0,
                "<": cmp_result < 0,
                "=": cmp_result == 0,
            }[op]
    return version.compare(parse_version(comparator)) == 0


def satisfies(version_text, range_text):
    version = parse_version(version_text)
    for alternative in str(range_text).split("||"):
        comparators = [c for c in alternative.strip().split() if c]
        if comparators and all(_satisfies_one(version, c) for c in comparators):
            return True
        if not comparators:
            return True
    return False


def max_satisfying(versions, range_text):
    candidates = [v for v in versions or [] if satisfies(v, range_text)]
    if not candidates:
        return None
    from functools import cmp_to_key

    return max(candidates, key=cmp_to_key(lambda a, b: parse_version(a).compare(parse_version(b))))
