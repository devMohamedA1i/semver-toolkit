"""CLI for dev-semver-toolkit."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import bump, compare_versions, satisfies


def build_parser():
    p = argparse.ArgumentParser(
        prog="dev-semver-toolkit", description="Parse, compare, and range-check SemVer versions."
    )
    sub = p.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="test a version against a range")
    check.add_argument("version")
    check.add_argument("range")
    check.add_argument("--json", action="store_true")
    cmp_cmd = sub.add_parser("compare", help="compare two versions")
    cmp_cmd.add_argument("a")
    cmp_cmd.add_argument("b")
    cmp_cmd.add_argument("--json", action="store_true")
    bump_cmd = sub.add_parser("bump", help="bump a version")
    bump_cmd.add_argument("version")
    bump_cmd.add_argument("--kind", choices=["major", "minor", "patch"], default="patch")
    bump_cmd.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "check":
            ok = satisfies(args.version, args.range)
            print(
                json.dumps({"version": args.version, "range": args.range, "satisfies": ok})
                if args.json
                else f"{args.version} vs {args.range}: {ok}"
            )
            return 0 if ok else 1
        if args.command == "compare":
            result = compare_versions(args.a, args.b)
            print(
                json.dumps({"a": args.a, "b": args.b, "compare": result})
                if args.json
                else f"compare={result}"
            )
            return 0
        result = bump(args.version, args.kind)
        print(json.dumps({"version": result}) if args.json else result)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
