#!/usr/bin/env python3
"""Extract a versioned section from CHANGELOG.md into a release-notes file.

Finds the `## [<version>]` heading (dated or not), captures the block up to the next `## [` heading or
the link references at the end of the file, strips blank edges, prepends a `## Changes since the last
Release` header (configurable), appends an `## Upstream versions` section, and writes the result.

The upstream pins are read from the fetch scripts that apply them (scripts/fetch_*.sh), so there is no
second copy to drift.

Lookup order: `## [<version>]`, then the base version for a prerelease (`0.2.0-rc1` -> `0.2.0`), then
`## [Unreleased]`. The last is useful when a tag was pushed before the heading was renamed.

Exit codes:
  0  section found + written to --output
  2  no matching section (neither version nor Unreleased); output not written

Used by .github/workflows/release.yml for the GitHub release body. scripts/build_release.py appends
the flashing and licensing sections after it.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Optional

REPO_ROOT = Path(__file__).resolve().parent.parent

# (display name, GitHub repo, fetch script, variable holding the pinned ref)
UPSTREAMS: tuple[tuple[str, str, str, str], ...] = (
    ("libDaisy", "electro-smith/libDaisy", "scripts/fetch_libs.sh", "LIBDAISY_SHA"),
    ("DaisySP", "electro-smith/DaisySP", "scripts/fetch_libs.sh", "DAISYSP_SHA"),
    ("Csound", "csound/csound", "scripts/fetch_csound.sh", "CSOUND_REF"),
    ("ChucK", "ccrma/chuck", "scripts/fetch_chuck.sh", "CHUCK_REF"),
)


def extract_section(changelog_text: str, version: str) -> Optional[str]:
    """Return the body under `## [<version>]`, or None if the heading is absent.

    Matches `## [0.1.0]` and the dated `## [0.1.0] - 2026-10-04`. The body ends at the next `## [`
    heading or the first link reference (`[0.1.0]: https://...`).
    """
    header = f"## [{version}]"
    out: list[str] = []
    in_section = False
    for line in changelog_text.splitlines():
        if line == header or line.startswith(header + " "):
            in_section = True
            continue
        if in_section and (line.startswith("## [") or re.match(r"\[[^\]]+\]: \S", line)):
            break
        if in_section:
            out.append(line)
    return "\n".join(out) if in_section else None


def read_pin(script_text: str, var: str) -> str:
    """Return the value a fetch script assigns to `var`: `VAR=x` or `VAR="${VAR:-x}"`.

    Raises KeyError if the script does not assign it.
    """
    m = re.search(rf'^{var}=(?:"\$\{{{var}:-([^}}]+)\}}"|(\S+))', script_text, re.MULTILINE)
    if not m:
        raise KeyError(var)
    return m.group(1) or m.group(2)


def upstream_versions(root: Path = REPO_ROOT) -> list[tuple[str, str, str]]:
    """Return (name, ref, url) for each upstream in UPSTREAMS. `/tree/` resolves a tag or a commit."""
    out = []
    for name, repo, script, var in UPSTREAMS:
        ref = read_pin((root / script).read_text(), var)
        out.append((name, ref, f"https://github.com/{repo}/tree/{ref}"))
    return out


def format_upstreams(versions: list[tuple[str, str, str]]) -> str:
    lines = ["## Upstream versions", ""]
    lines += [f"- {name}: [{ref}]({url})" for name, ref, url in versions]
    return "\n".join(lines)


def strip_blank_edges(text: str) -> str:
    lines = text.splitlines()
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


def render(version: str, changelog_text: str, header: str = "Changes since the last Release",
           root: Path = REPO_ROOT) -> Optional[str]:
    """Return the notes for `version`, or None if neither it nor Unreleased has a non-empty section."""
    # A prerelease (`0.2.0-rc1`) shares its final version's section.
    for name in dict.fromkeys([version, version.split("-", 1)[0], "Unreleased"]):
        section = extract_section(changelog_text, name)
        if section is not None and section.strip():
            break
        print(f"no '## [{name}]' section in CHANGELOG", file=sys.stderr)
    else:
        return None
    body = strip_blank_edges(section)
    return f"## {header}\n\n{body}\n\n{format_upstreams(upstream_versions(root))}\n"


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Extract a CHANGELOG.md section into a release notes file.")
    parser.add_argument(
        "version",
        help='Release version, e.g. "0.1.2" or "0.2.0-rc1". Looks up `## [<version>]`, then the '
        "prerelease's base version, then `## [Unreleased]`.",
    )
    parser.add_argument(
        "--changelog",
        default="CHANGELOG.md",
        help="Path to CHANGELOG.md (default: %(default)s).",
    )
    parser.add_argument(
        "--output",
        "-o",
        default="release-notes.md",
        help="Where to write the extracted notes (default: %(default)s).",
    )
    parser.add_argument(
        "--header",
        default="Changes since the last Release",
        help='Text after the leading "## " on line 1 of the output (default: "%(default)s").',
    )
    args = parser.parse_args(argv)

    notes = render(args.version, Path(args.changelog).read_text(), args.header)
    if notes is None:
        print(f"no CHANGELOG section found for '{args.version}' or 'Unreleased'", file=sys.stderr)
        return 2

    Path(args.output).write_text(notes)
    print(f"wrote {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
