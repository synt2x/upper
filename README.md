# upper

[![CI](https://github.com/synt2x/upper/actions/workflows/ci.yml/badge.svg)](https://github.com/synt2x/upper/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A tiny CLI that changes the case of text. Pass it as an argument or pipe it on stdin. No dependencies, no network, no surprises.

```
$ upper "привет мир"
ПРИВЕТ МИР

$ echo "Привет, мир!" | upper --mode snake
privet_mir
```

## Modes

| Mode | Example input | Output |
| --- | --- | --- |
| `upper` (default) | `Привет мир` | `ПРИВЕТ МИР` |
| `lower` | `Привет мир` | `привет мир` |
| `title` | `привет мир` | `Привет Мир` |
| `snake` | `Привет, мир!` | `privet_mir` |
| `camel` | `Привет мир` | `privetMir` |
| `kebab` | `Привет мир` | `privet-mir` |

`snake`, `camel` and `kebab` transliterate Unicode to ASCII (Cyrillic is mapped, Latin accents are decomposed with `unicodedata`) and turn anything that is not a letter or digit into a separator. Emoji are dropped in these three modes.

A trailing newline is preserved exactly when the input had one; no newline is added otherwise.

## Install

Python 3.10+ and nothing else.

With pipx, from a clone of this repository:

```bash
git clone https://github.com/synt2x/upper.git
cd upper
pipx install .
upper --version
```

Without pipx, copy the script into a directory on your `PATH`:

```bash
chmod +x upper.py
mkdir -p ~/.local/bin
cp upper.py ~/.local/bin/upper
upper --version
```

Or run it in place: `python3 upper.py --help`.

## Examples

```bash
# 1. Default mode upper-cases everything
upper "hello world"
# HELLO WORLD

# 2. Stream a file through snake_case
cat names.txt | upper --mode snake
# each line becomes a slug; the final newline is kept

# 3. Build a camelCase identifier from any text
upper --mode camel "user profile name"
# userProfileName
```

More:

```bash
upper --mode kebab "Привет мир"      # privet-mir
upper --mode lower "ПРИВЕТ МИР"      # привет мир
upper --mode title "привет мир"      # Привет Мир
```

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | success |
| `1` | input/output error |
| `2` | bad invocation (unknown mode, unknown option) |

## Development

```bash
python -m pytest -q     # or: make test
```

Tests live in `tests/` and cover every mode plus empty input, whitespace-only input, emoji, Cyrillic transliteration and newline preservation.

## License

MIT. See [LICENSE](LICENSE).
