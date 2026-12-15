# dev-semver-toolkit

Full Semantic Versioning 2.0 parser, comparator, range evaluator (`^`, `~`, comparisons, `||`), and prerelease sorter. A Python package for developer tooling, ASTs, code generators, and linters that runs locally, with a test suite designed to pass completely offline.

## Problem

Version math seems trivial until prereleases, build metadata, and caret ranges on 0.x versions bite. This toolkit implements the spec ordering exactly.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Check a range:

```bash
dev-semver-toolkit check 1.9.0 "^1.2.3"
```

3. Bump a version:

```bash
dev-semver-toolkit bump 1.2.3 --kind minor
```

## Architecture

Ordering follows the spec: core comparison, release > prerelease, numeric identifiers compare numerically and sort before alphanumeric, shorter prerelease lists sort first. Caret ranges lock major (or minor/patch for 0.x), tilde locks minor.

## Usage

```python
from dev_semver_toolkit import satisfies, parse_version

print(satisfies("1.9.0", "^1.2.3"), parse_version("1.0.0-rc.1"))
```

CLI commands: `check VERSION RANGE [--json]`, `compare A B [--json]`, and `bump VERSION [--kind major|minor|patch] [--json]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
