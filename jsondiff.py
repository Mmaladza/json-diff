import json, sys, argparse
from pathlib import Path


def diff(old, new, path="", ignore_keys=None):
    ignore_keys = ignore_keys or set()
    changes = []
    if type(old) != type(new):
        changes.append({"op": "changed", "path": path, "old": old, "new": new}); return changes
    if isinstance(old, dict):
        for k in sorted(set(old) | set(new)):
            if k in ignore_keys: continue
            p = f"{path}.{k}" if path else k
            if   k not in old: changes.append({"op": "added",   "path": p, "new": new[k]})
            elif k not in new: changes.append({"op": "removed",  "path": p, "old": old[k]})
            else: changes.extend(diff(old[k], new[k], p, ignore_keys))
    elif isinstance(old, list):
        for i in range(max(len(old), len(new))):
            p = f"{path}[{i}]"
            if   i >= len(old): changes.append({"op": "added",   "path": p, "new": new[i]})
            elif i >= len(new): changes.append({"op": "removed",  "path": p, "old": old[i]})
            else: changes.extend(diff(old[i], new[i], p, ignore_keys))
    elif old != new:
        changes.append({"op": "changed", "path": path, "old": old, "new": new})
    return changes


def summary(changes):
    counts = {"added": 0, "removed": 0, "changed": 0}
    for c in changes:
        counts[c["op"]] += 1
    return counts


def format_text(changes):
    lines = []
    for c in changes:
        if   c["op"] == "added":   lines.append(f"  + {c['path']}: {json.dumps(c['new'])}")
        elif c["op"] == "removed": lines.append(f"  - {c['path']}: {json.dumps(c['old'])}")
        elif c["op"] == "changed": lines.append(f"  ~ {c['path']}: {json.dumps(c['old'])} -> {json.dumps(c['new'])}")
    return "
".join(lines)


def main():
    p = argparse.ArgumentParser(description="Deep JSON diff tool")
    p.add_argument("old"); p.add_argument("new")
    p.add_argument("--format", choices=["text","json"], default="text")
    p.add_argument("--ignore", nargs="*", default=[], metavar="KEY", help="Keys to ignore")
    p.add_argument("--summary", action="store_true")
    args = p.parse_args()

    old     = json.loads(Path(args.old).read_text())
    new     = json.loads(Path(args.new).read_text())
    changes = diff(old, new, ignore_keys=set(args.ignore))

    if args.format == "json":
        print(json.dumps({"changes": changes, "summary": summary(changes)}, indent=2)); return

    if not changes: print("No differences."); return
    s = summary(changes)
    if args.summary:
        print(f"Added: {s['added']}  Removed: {s['removed']}  Changed: {s['changed']}")
    else:
        print(f"{len(changes)} change(s):  +{s['added']} -{s['removed']} ~{s['changed']}
")
        print(format_text(changes))


if __name__ == "__main__":
    main()
