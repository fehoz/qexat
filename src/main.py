"""qexat: line ending.

Each line is one string. ``ok``: ends in LF. ``fix``: ends in CRLF or a lone
CR, which --fix rewrites to LF. ``warn``: the last line has no terminator, or
a line contains a Unicode line separator (U+2028, U+2029, U+0085).

>>> split_strings("a\\nb\\r\\nc\\rd")
[('a', '\\n'), ('b', '\\r\\n'), ('c', '\\r'), ('d', '')]
>>> classify("a", "\\n")
'ok'
>>> classify("a", "\\r\\n")
'fix'
>>> classify("a", "")
'warn'
>>> classify("a\\u2028b", "\\n")
'warn'
>>> import tempfile, os
>>> p = os.path.join(tempfile.mkdtemp(), "t.txt")
>>> _ = open(p, "wb").write(b"one\\ntwo\\r\\nthree")
>>> run([p])
qexat: string 1: ok - one
qexat: string 2: fix - two
qexat: string 3: warn - three
1
>>> run(["--max", "1", p])
qexat: string 1: ok - one
0
>>> run(["--fix", "--quiet", p])
1
>>> open(p + ".fixed", "rb").read()
b'one\\ntwo\\nthree\\n'
>>> run([])
2
"""
import sys

VERSION = "0.3.6"
USAGE = "usage: qexat [--fix] [--stdin] [--max N] [--quiet] FILE"
SEPARATORS = "  \u0085"


def split_strings(text):
    """Split text into (content, terminator) pairs, keeping the exact terminator."""
    out, i, start = [], 0, 0
    while i < len(text):
        c = text[i]
        if c == "\n":
            out.append((text[start:i], "\n"))
            start = i + 1
        elif c == "\r":
            end = i + 2 if text[i + 1 : i + 2] == "\n" else i + 1
            out.append((text[start:i], text[i:end]))
            start, i = end, end - 1
        i += 1
    if start < len(text):
        out.append((text[start:], ""))
    return out


def classify(content, term):
    """Return ok, fix or warn for one string and its terminator."""
    if term == "" or any(c in content for c in SEPARATORS):
        return "warn"
    return "ok" if term == "\n" else "fix"


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    fix = quiet = use_stdin = False
    limit = None
    paths = []
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--fix":
            fix = True
        elif a == "--quiet":
            quiet = True
        elif a in ("--stdin", "-"):
            use_stdin = True
        elif a == "--max":
            try:
                limit = int(args.pop(0))
                assert limit > 0
            except (IndexError, ValueError, AssertionError):
                print("qexat: --max needs a positive integer", file=sys.stderr)
                return 2
        elif a.startswith("-"):
            print("qexat: unknown flag " + a, file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if not use_stdin and len(paths) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        if use_stdin:
            text = sys.stdin.buffer.read().decode("utf-8")
        else:
            with open(paths[0], encoding="utf-8", newline="") as fh:
                text = fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        print("qexat: cannot read input: %s" % exc, file=sys.stderr)
        return 2
    strings = split_strings(text)[:limit]
    worst = 0
    for n, (content, term) in enumerate(strings, 1):
        status = classify(content, term)
        worst |= status != "ok"
        if not quiet:
            print("qexat: string %d: %s - %s" % (n, status, content[:70]))
    if fix and not use_stdin:
        with open(paths[0] + ".fixed", "w", encoding="utf-8", newline="") as out:
            out.write("".join(c + "\n" for c, _ in strings))
    return 1 if worst else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
