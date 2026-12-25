# diff

Finds what changed between two texts, writes and applies patches, and merges, for Foundation
programs.

- `Unified` writes the changes in the unified format that `patch` and `git apply` read.
- `Apply` changes a text as such a patch says. Hunks that have moved are found again. When one does
  not fit, nothing is changed and the error names it.
- `Merge` brings two sets of changes to one text together. Where they contradict each other it keeps
  both between marks and counts the conflicts.
- `Lines` lists the changes line by line, and `Words` word by word, to show what changed inside a
  line.
- `Compare` does the same for anything that can be given numbers.

The changes are the fewest there can be. Texts that differ in thousands of places may get a few more,
so that they do not take too long.

## Use

```
dependency diff ^0.1.0 registry foundation
```

```foundation
import diff
import std.text

fn review(before String, after String) String {
    diff.Unified("a/notes.txt", "b/notes.txt", before, after, 3)
}

fn combined(base String, mine String, yours String) Option<String> {
    const merged = diff.Merge(base, mine, yours, "mine", "yours")
    if merged.Conflicts > 0 return .None
    .Some(text.Copy(merged.Text))
}
```

`python3 main.py` in `gen/` makes random texts and asks `git` for their patches and merges, which the
tests compare with.

## License

MIT OR Apache-2.0.
