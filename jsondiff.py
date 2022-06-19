import json, sys, argparse
from pathlib import Path


def diff(old, new, path=""):
    changes = []
    if type(old) != type(new):
        changes.append({"op": "changed", "path": path, "old": old, "new": new})
        return changes
    if isinstance(old, dict):
        for k in sorted(set(old) | set(new)):
            p = f"{path}.{k}" if path else k
            if k not in old:   changes.append({"op": "added",   "path": p, "new": new[k]})
            elif k not in new: changes.append({"op": "removed",  "path": p, "old": old[k]})
            else: changes.extend(diff(old[k], new[k], p))
    elif isinstance(old, list):
        for i in range(max(len(old), len(new))):
            p = f"{path}[{i}]"
            if   i >= len(old): changes.append({"op": "added",   "path": p, "new": new[i]})
            elif i >= len(new): changes.append({"op": "removed",  "path": p, "old": old[i]})
            else: changes.extend(diff(old[i], new[i], p))
    elif old != new:
        changes.append({"op": "changed", "path": path, "old": old, "new": new})
    return changes


def format_text(changes):
    lines = []
    for c in changes:
        if   c["op"] == "added":   lines.append(f"  + {c['path']}: {json.dumps(c['new'])}")
        elif c["op"] == "removed": lines.append(f"  - {c['path']}: {json.dumps(c['old'])}")
        elif c["op"] == "changed": lines.append(f"  ~ {c['path']}: {json.dumps(c['old'])} -> {json.dumps(c['new'])}")
    return "
".join(lines)


def main():
    p = argparse.ArgumentParser(description="Deep JSON diff")
    p.add_argument("old"); p.add_argument("new")
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--no-color", action="store_true")
    args = p.parse_args()

    old = json.loads(Path(args.old).read_text())
    new = json.loads(Path(args.new).read_text())
    changes = diff(old, new)

    if args.format == "json":
        print(json.dumps(changes, indent=2))
    else:
        if not changes: print("No differences."); return
        print(f"{len(changes)} change(s):
")
        print(format_text(changes))


if __name__ == "__main__":
    main()
