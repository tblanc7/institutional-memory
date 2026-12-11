"""
Save the current content of the memory store to a local JSON file.

run_session_1.py, run_session_2.py and run_session_3_adversarial.py already
take a snapshot at the end of each session (labels s1, s2, s3). Use this
script for an extra snapshot at any time. Compare two snapshots with
diff_memory.py, or narrate the change with previously_on.py.

Snapshots go to outputs/memory_snapshots/ (ignored by git), in the format of
inspect_memory.save_snapshot().

Usage:
    python snapshot_memory.py             # label = UTC timestamp
    python snapshot_memory.py before-demo # custom label
"""

import os
import sys
from datetime import datetime, timezone

from inspect_memory import save_snapshot


def main() -> None:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("Set ANTHROPIC_API_KEY before running.")
    label = sys.argv[1] if len(sys.argv) > 1 else f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    save_snapshot(label)


if __name__ == "__main__":
    main()
