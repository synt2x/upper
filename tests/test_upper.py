"""Tests for upper: conversion rules and CLI behaviour."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

import upper

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "upper.py"


def run_cli(*args: str, stdin: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        input=stdin,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


@pytest.mark.parametrize(
    ("mode", "expected"),
    [
        ("upper", "ПРИВЕТ МИР"),
        ("lower", "привет мир"),
        ("title", "Привет Мир"),
        ("snake", "privet_mir"),
        ("camel", "privetMir"),
        ("kebab", "privet-mir"),
    ],
)
def test_modes_happy_path(mode: str, expected: str) -> None:
    assert upper.convert("Привет мир", mode) == expected


def test_default_mode_is_upper() -> None:
    assert upper.convert("hello world") == "HELLO WORLD"


def test_cyrillic_snake_transliteration() -> None:
    assert upper.convert("Ёжик, в тумане!", "snake") == "yozhik_v_tumane"


def test_punctuation_and_spaces_become_one_separator() -> None:
    assert upper.convert("  hello---world?!  ", "kebab") == "hello-world"


def test_empty_string() -> None:
    for mode in upper.MODES:
        assert upper.convert("", mode) == ""


def test_whitespace_only() -> None:
    assert upper.convert("   ", "upper") == "   "
    assert upper.convert("   ", "snake") == ""
    assert upper.convert(" \t\n", "camel") == "\n"


def test_emoji_are_preserved_for_text_modes_and_dropped_for_slugs() -> None:
    assert upper.convert("hello 🌍", "upper") == "HELLO 🌍"
    assert upper.convert("hello 🌍", "snake") == "hello"
    assert upper.convert("🚀🚀", "snake") == ""


def test_trailing_newline_is_preserved() -> None:
    assert upper.convert("Привет мир\n", "snake") == "privet_mir\n"
    assert upper.convert("hello\r\n", "upper") == "HELLO\r\n"


def test_no_trailing_newline_is_added() -> None:
    assert upper.convert("hello", "upper") == "HELLO"


def test_cli_reads_stdin() -> None:
    result = run_cli("--mode", "snake", stdin="Привет, мир!\n")
    assert result.returncode == 0
    assert result.stdout == "privet_mir\n"


def test_cli_uses_argument_over_stdin() -> None:
    result = run_cli("--mode", "kebab", "Hello World", stdin="ignored")
    assert result.returncode == 0
    assert result.stdout == "hello-world"


def test_cli_empty_argument() -> None:
    result = run_cli("")
    assert result.returncode == 0
    assert result.stdout == ""


def test_cli_version() -> None:
    result = run_cli("--version")
    assert result.returncode == 0
    assert upper.__version__ in result.stdout


def test_cli_help_lists_modes() -> None:
    result = run_cli("--help")
    assert result.returncode == 0
    for mode in upper.MODES:
        assert mode in result.stdout


def test_cli_rejects_unknown_mode() -> None:
    result = run_cli("--mode", "shout", "hello")
    assert result.returncode == 2
    assert "invalid choice" in result.stderr
