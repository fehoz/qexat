# Using qexat

This usage guide shows how to run qexat on text strings, from a one-off line ending check to a step in a CI job.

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
