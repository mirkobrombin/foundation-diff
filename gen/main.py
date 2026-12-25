"""Makes random texts and asks git for their patches and merges.

Each case is a line with its kind and the sizes of its parts, then the parts.
A patch has the old text, the patch and the new text. A merge has the base, both
sides and what git makes of them, and is left out when the sides contradict.
"""

import os
import random
import subprocess
import tempfile

random.seed(8)
HERE = os.path.dirname(os.path.abspath(__file__))


def text(size):
    lines = [random.choice(["a", "b", "", "}", f"line {random.randrange(40)}", "é ü"]) for _ in range(size)]
    return "\n".join(lines) + random.choice(["\n", "\n", ""]) if lines else ""


def changed(source, count):
    lines = source.splitlines(keepends=True)
    for _ in range(count):
        at = random.randrange(len(lines) + 1)
        kind = random.randrange(3)
        if kind == 0 or at == len(lines):
            lines.insert(at, f"new {random.randrange(99)}\n")
        elif kind == 1:
            del lines[at]
        else:
            lines[at] = f"other {random.randrange(99)}\n"
    # A line without a line feed can only be the last.
    lines = [line if line.endswith("\n") or at == len(lines) - 1 else line + "\n" for at, line in enumerate(lines)]
    out = "".join(lines)
    return out[:-1] if out.endswith("\n") and random.random() < 0.15 else out


def git(folder, *words):
    return subprocess.run(["git", *words], cwd=folder, capture_output=True, check=False)


def put(folder, name, value):
    with open(os.path.join(folder, name), "w", encoding="utf-8") as file:
        file.write(value)


with open(os.path.join(HERE, "..", "testdata", "git.bin"), "wb") as out, tempfile.TemporaryDirectory() as folder:

    def case(kind, *parts):
        sizes = " ".join(str(len(part)) for part in parts)
        out.write(f"{kind} {sizes}\n".encode() + b"".join(parts))

    for _ in range(400):
        old = text(random.randrange(30))
        new = changed(old, random.randrange(1, 6))
        if old == new:
            continue
        put(folder, "old", old)
        put(folder, "new", new)
        patch = git(folder, "diff", "--no-index", f"-U{random.choice([0, 1, 3])}", "old", "new").stdout
        case("patch", old.encode(), patch, new.encode())
    for _ in range(400):
        base = "".join(f"line {at}\n" for at in range(random.randrange(5, 40)))
        names = {"base": base, "ours": changed(base, 2), "theirs": changed(base, 2)}
        for name, value in names.items():
            put(folder, name, value)
        got = git(folder, "merge-file", "-p", "ours", "base", "theirs")
        want = got.stdout if got.returncode == 0 else b""
        case("merge", *(value.encode() for value in names.values()), want)
