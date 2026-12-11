"""
Show what changed in the memory store between two snapshots.

With no arguments, compares the two most recent snapshots of the current
memory store. Works offline: it only reads the files in
outputs/memory_snapshots/ written by the run_session_* scripts and
snapshot_memory.py.

Usage:
    python diff_memory.py
    python diff_memory.py s1 s2                 # by label
    python diff_memory.py OLD.json NEW.json     # by path
"""

import difflib
import json
import sys
from pathlib import Path

from inspect_memory import SNAPSHOT_DIR


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def contents(snapshot: dict) -> dict[str, str]:
    """{path: content}. Accepts both {path: {content: ...}} and {path: content}."""
    return {
        path: memory["content"] if isinstance(memory, dict) else memory
        for path, memory in snapshot["memories"].items()
    }


def resolve(arg: str) -> Path:
    path = Path(arg)
    return path if path.suffix == ".json" else SNAPSHOT_DIR / f"{arg}.json"


def snapshots_of(store_id: str) -> list[Path]:
    """Snapshots of one memory store, oldest first."""
    found = [(load(p), p) for p in SNAPSHOT_DIR.glob("*.json")]
    return [p for snap, p in sorted(found, key=lambda x: x[0]["taken_at"]) if snap["memory_store_id"] == store_id]


def latest_two() -> tuple[Path, Path]:
    store_id_path = Path(".memory_store_id")
    if not store_id_path.exists():
        raise SystemExit("Missing .memory_store_id. Run create_agent.py first.")
    store_id = store_id_path.read_text().strip()

    # Skip snapshots left over from earlier agents (other memory stores).
    paths = snapshots_of(store_id)
    if len(paths) < 2:
        raise SystemExit(
            f"Need two snapshots of {store_id}, found {len(paths)}. "
            "Run the sessions (they take one each) or snapshot_memory.py."
        )
    return paths[-2], paths[-1]


def diff_lines(path: str, old: str, new: str) -> list[str]:
    return list(
        difflib.unified_diff(
            old.splitlines(),
            new.splitlines(),
            fromfile=f"{path} (before)",
            tofile=f"{path} (after)",
            lineterm="",
        )
    )


def main() -> None:
    args = sys.argv[1:]
    if len(args) == 2:
        old_path, new_path = resolve(args[0]), resolve(args[1])
    elif not args:
        old_path, new_path = latest_two()
    else:
        raise SystemExit("Usage: python diff_memory.py [OLD NEW]  (labels or .json paths)")

    old = contents(load(old_path))
    new = contents(load(new_path))

    added = sorted(new.keys() - old.keys())
    removed = sorted(old.keys() - new.keys())
    modified = sorted(p for p in old.keys() & new.keys() if old[p] != new[p])
    unchanged = len(old.keys() & new.keys()) - len(modified)

    print(f"Before: {old_path}\nAfter:  {new_path}")
    print(
        f"\n{len(added)} added, {len(modified)} modified, "
        f"{len(removed)} removed, {unchanged} unchanged"
    )
    for label, paths in (("+", added), ("~", modified), ("-", removed)):
        for path in paths:
            print(f"  {label} {path}")

    # Full line-by-line detail, added and removed files included.
    color = sys.stdout.isatty()
    for path in sorted(added + modified + removed):
        print("\n" + "=" * 60)
        for line in diff_lines(path, old.get(path, ""), new.get(path, "")):
            if color and line.startswith("+"):
                line = f"\033[32m{line}\033[0m"
            elif color and line.startswith("-"):
                line = f"\033[31m{line}\033[0m"
            print(line)


if __name__ == "__main__":
    main()
