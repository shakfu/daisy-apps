"""Tests for release_notes.py and build_release.py's notes. Runs under pytest, or standalone."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_release  # noqa: E402
import release_notes  # noqa: E402

CHANGELOG = """\
# Changelog

## [Unreleased]

## [0.2.0] - 2026-12-11

### Added

- thing two

## [0.1.0] - 2026-10-04

- thing one

[Unreleased]: https://example.com/compare/0.2.0...HEAD
[0.1.0]: https://example.com/releases/tag/0.1.0
"""


def test_dated_heading_matches():
    assert release_notes.extract_section(CHANGELOG, "0.2.0").strip() == "### Added\n\n- thing two"


def test_version_prefix_does_not_match_a_longer_version():
    assert release_notes.extract_section(CHANGELOG, "0.1") is None


def test_last_section_stops_at_link_references():
    assert release_notes.extract_section(CHANGELOG, "0.1.0").strip() == "- thing one"


def test_missing_version_falls_back_to_unreleased():
    text = CHANGELOG.replace("## [Unreleased]\n", "## [Unreleased]\n\n- pending\n")
    notes = release_notes.render("9.9.9", text)
    assert "- pending" in notes and "thing two" not in notes


def test_no_section_at_all_returns_none():
    assert release_notes.render("9.9.9", CHANGELOG) is None


def test_read_pin_plain_and_env_default_forms():
    text = 'LIBDAISY_SHA=cc146d5   # comment\nCSOUND_REF="${CSOUND_REF:-7.0.0-beta.16}"\n'
    assert release_notes.read_pin(text, "LIBDAISY_SHA") == "cc146d5"
    assert release_notes.read_pin(text, "CSOUND_REF") == "7.0.0-beta.16"


def test_every_upstream_pin_is_found_in_the_real_fetch_scripts():
    names = [name for name, _ref, _url in release_notes.upstream_versions()]
    assert names == ["libDaisy", "DaisySP", "Csound", "ChucK"]


def test_render_has_header_body_and_upstreams_in_order():
    notes = release_notes.render("0.2.0", CHANGELOG)
    assert notes.index("## Changes since the last Release") < notes.index("thing two") \
        < notes.index("## Upstream versions")


def test_install_notes_names_gpl_engines_only_when_shipped():
    assert "## Licensing" in build_release.install_notes("1.0", ["qdelay", "reverb"], ["patch"])
    assert "## Licensing" not in build_release.install_notes("1.0", ["reverb"], ["patch"])


if __name__ == "__main__":
    tests = [f for n, f in sorted(globals().items()) if n.startswith("test_")]
    for t in tests:
        t()
        print(f"ok    {t.__name__}")
    print(f"{len(tests)} cases, 0 failed")
