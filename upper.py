#!/usr/bin/env python3
"""upper - change the case of text from stdin or an argument.

Standard library only. See README.md for usage and examples.
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from typing import Sequence, TextIO

__version__ = "0.1.0"

MODES = ("upper", "lower", "title", "snake", "camel", "kebab")

# Cyrillic -> ASCII. NFKD handles Latin accents (e -> e with acute -> "e"),
# but it cannot decompose Cyrillic, so the common alphabets are mapped here.
_CYRILLIC = {
    # Russian
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e",
    "ё": "yo", "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k",
    "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
    "с": "s", "т": "t", "у": "u", "ф": "f", "х": "kh", "ц": "ts",
    "ч": "ch", "ш": "sh", "щ": "shch", "ъ": "", "ы": "y", "ь": "",
    "э": "e", "ю": "yu", "я": "ya",
    # Ukrainian
    "і": "i", "ї": "yi", "є": "ye", "ґ": "g",
    # Belarusian
    "ў": "u",
    # Serbian
    "ђ": "dj", "ј": "j", "љ": "lj", "њ": "nj", "ћ": "c", "џ": "dz",
    # Latin letters that NFKD does not decompose
    "ß": "ss", "æ": "ae", "œ": "oe", "ø": "o", "ł": "l", "đ": "d",
    "ð": "d", "þ": "th",
}

_WORD_RE = re.compile(r"[a-z0-9]+")
_SLUG_MODES = ("snake", "camel", "kebab")


def split_trailing_newline(text: str) -> tuple[str, str]:
    """Return the text without its final newline characters and that ending."""
    index = len(text)
    while index > 0 and text[index - 1] in "\r\n":
        index -= 1
    return text[:index], text[index:]


def transliterate(text: str) -> str:
    """Turn a Unicode string into lowercase ASCII, dropping unknown characters."""
    result: list[str] = []
    for char in text.lower():
        mapped = _CYRILLIC.get(char)
        if mapped is not None:
            result.append(mapped)
            continue
        for part in unicodedata.normalize("NFKD", char):
            if ord(part) < 128:
                result.append(part)
    return "".join(result)


def slug_words(text: str) -> list[str]:
    """Split text into lowercase ASCII words; punctuation is a separator."""
    return _WORD_RE.findall(transliterate(text))


def to_snake(text: str) -> str:
    return "_".join(slug_words(text))


def to_kebab(text: str) -> str:
    return "-".join(slug_words(text))


def to_camel(text: str) -> str:
    words = slug_words(text)
    if not words:
        return ""
    head = words[0]
    tail = "".join(word[:1].upper() + word[1:] for word in words[1:])
    return head + tail


def convert(text: str, mode: str = "upper") -> str:
    """Convert text to the requested mode, preserving a trailing newline."""
    if mode not in MODES:
        raise ValueError(f"unknown mode: {mode}")

    body, ending = split_trailing_newline(text)

    if mode == "upper":
        converted = body.upper()
    elif mode == "lower":
        converted = body.lower()
    elif mode == "title":
        converted = body.title()
    elif mode == "snake":
        converted = to_snake(body)
    elif mode == "camel":
        converted = to_camel(body)
    else:
        converted = to_kebab(body)

    return converted + ending


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="upper",
        description="Change the case of text from stdin or an argument.",
        epilog=(
            "modes:\n"
            "  upper  HELLO WORLD (default)\n"
            "  lower  hello world\n"
            "  title  Hello World\n"
            "  snake  hello_world\n"
            "  camel  helloWorld\n"
            "  kebab  hello-world\n"
            "\n"
            "examples:\n"
            "  upper 'привет мир'\n"
            "  echo 'Привет, мир!' | upper --mode snake\n"
            "  upper --mode camel 'user profile name'\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "text",
        nargs="?",
        metavar="TEXT",
        help="text to convert; reads stdin when omitted",
    )
    parser.add_argument(
        "--mode",
        choices=MODES,
        default="upper",
        help="case conversion mode (default: upper)",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def reconfigure_utf8(stream: TextIO) -> None:
    """Best-effort UTF-8 for stdin/stdout on platforms with a narrow locale."""
    reconfigure = getattr(stream, "reconfigure", None)
    if reconfigure is None:
        return
    try:
        reconfigure(encoding="utf-8")
    except (OSError, ValueError):
        pass


def read_text(argument: str | None) -> str:
    if argument is not None:
        return argument
    return sys.stdin.read()


def main(argv: Sequence[str] | None = None) -> int:
    # Do this before argparse so --help is UTF-8 even on a narrow locale.
    reconfigure_utf8(sys.stdin)
    reconfigure_utf8(sys.stdout)

    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        text = read_text(args.text)
    except (OSError, UnicodeError) as exc:
        print(f"upper: cannot read input: {exc}", file=sys.stderr)
        return 1

    result = convert(text, args.mode)

    try:
        sys.stdout.write(result)
        sys.stdout.flush()
    except BrokenPipeError:
        return 0
    except (OSError, UnicodeError) as exc:
        print(f"upper: cannot write output: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
