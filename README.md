# qexat

qexat grew out of a script I kept copying between projects to handle line ending in text strings.

qexat: compact text utility for line ending (python)


## Links

- [Releases](https://github.com/fehoz/qexat/releases) and [wiki](https://github.com/fehoz/qexat/wiki)

## Install

```sh
pip install git+https://github.com/fehoz/qexat
```

No runtime dependencies. Tested with Python 3.10+.

## Usage

```sh
python -m qexat input.txt
```

Or from code:

```python
from main import run

status = run(["--fix", "data.text"])
print(status)
```

Exit status is 0 when every string passes, 1 when something needs attention, 2 on bad input.

## Options

| Flag | What it does |
|---|---|
| `--fix` | write a corrected copy next to the input |
| `--stdin` | read from standard input instead of a file |
| `--max N` | stop after N strings |
| `--quiet` | print nothing, only set the exit code |

## Why

The tool exists because Unicode normalization (NFC vs NFD) changes byte-level comparisons. A related trap is that whitespace includes more than space and tab in Unicode.

## Edge cases it handles

- Grapheme clusters, not code points, are what users see as characters.
- The longest common subsequence is quadratic in time without pruning.
- Case folding is not the same as lowercasing for some scripts.
- A similarity ratio needs a stated denominator to be comparable.

## FAQ

**Does it change my text strings?**
Only with `--fix`, and then it writes a new file; the input is never modified in place.

**Why not use a bigger library?**
Use one if you already depend on it. This is for scripts and CI jobs where a single file is easier to audit.

**Can it run in CI?**
Yes. The exit codes are the contract; `--report json` gives machine-readable details.


## Contributing

Small pull requests with a test case are welcome.

## Background

Unicode normalization (NFC vs NFD) changes byte-level comparisons. Whitespace includes more than space and tab in Unicode. Grapheme clusters, not code points, are what users see as characters. The longest common subsequence is quadratic in time without pruning. Case folding is not the same as lowercasing for some scripts. A similarity ratio needs a stated denominator to be comparable.

## Example report

```
qexat: string 1: warn - Unicode normalization (NFC vs NFD) changes byte-level compar
qexat: string 2: fix - whitespace includes more than space and tab in Unicode
qexat: string 3: ok - grapheme clusters, not code points, are what users see as ch
qexat: string 4: warn - the longest common subsequence is quadratic in time without 
qexat: string 5: fix - case folding is not the same as lowercasing for some scripts
```

## Testing

The test suite feeds each edge case above through the main.py entry point and compares the report byte for byte with a stored expectation. Add a fixture and an expected report for every bug you fix.

## Design choices

The parser never guesses silently; it reports ambiguity. There is no configuration file, only flags. Findings are sorted so output is stable.

## Changelog

- 0.1.0: first release.
