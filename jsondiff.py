import json
import sys
from pathlib import Path


def diff(old, new, path=""):
    changes = []
    if type(old) != type(new):
        changes.append(("changed", path, old, new))
        return changes

    if isinstance(old, dict):
        all_keys = set(old) | set(new)
        for k in sorted(all_keys):
            p = f"{path}.{k}" if path else k
            if k not in old:
                changes.append(("added", p, None, new[k]))
            elif k not in new:
                changes.append(("removed", p, old[k], None))
            else:
                changes.extend(diff(old[k], new[k], p))
    elif isinstance(old, list):
        for i in range(max(len(old), len(new))):
            p = f"{path}[{i}]"
            if i >= len(old):
                changes.append(("added",   p, None, new[i]))
            elif i >= len(new):
                changes.append(("removed", p, old[i], None))
            else:
                changes.extend(diff(old[i], new[i], p))
    elif old != new:
        changes.append(("changed", path, old, new))

    return changes


def format_changes(changes):
    lines = []
    for kind, path, old, new in changes:
        if kind == "added":
            lines.append(f"  + {path}: {json.dumps(new)}")
        elif kind == "removed":
            lines.append(f"  - {path}: {json.dumps(old)}")
        elif kind == "changed":
            lines.append(f"  ~ {path}: {json.dumps(old)} -> {json.dumps(new)}")
    return "
".join(lines)


def main():
    if len(sys.argv) < 3:
        print("Usage: jsondiff.py <old.json> <new.json>"); sys.exit(1)
    old = json.loads(Path(sys.argv[1]).read_text())
    new = json.loads(Path(sys.argv[2]).read_text())
    changes = diff(old, new)
    if not changes:
        print("No differences.")
    else:
        print(f"{len(changes)} change(s):
")
        print(format_changes(changes))


if __name__ == "__main__":
    main()
