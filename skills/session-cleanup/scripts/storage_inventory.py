"""Measure allocated folder sizes with the system du command."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import time


def measure(root, depth, seconds):
    command = ["du", "-P", "-x", "-k", "-d", str(depth), str(root)]
    with subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE) as worker:
        try:
            data, errors = worker.communicate(timeout=seconds)
            status = "complete" if worker.returncode == 0 else "partial"
        except subprocess.TimeoutExpired:
            worker.kill()
            data, errors = worker.communicate()
            status = "timed out"
        except KeyboardInterrupt:
            worker.kill()
            worker.communicate()
            raise
    rows = []
    for line in os.fsdecode(data).splitlines():
        size, _, path = line.partition("\t")
        if size.isascii() and size.isdigit() and path.startswith("/"):
            rows.append(dict(path=path, allocated_bytes=int(size) * 1024))
        elif status == "complete":
            status = "partial"
    if not any(row["path"] == str(root) for row in rows) and status == "complete":
        status = "partial"
    return dict(root=str(root), status=status, rows=rows, errors=os.fsdecode(errors).splitlines())


def inventory(paths, depth, seconds):
    started = time.monotonic()
    seen = set()
    scopes = []
    for path in paths:
        remaining = seconds - (time.monotonic() - started)
        if remaining <= 0:
            scopes.append(dict(root=str(path), status="not scanned", rows=[], errors=[]))
            continue
        try:
            root = path.expanduser().resolve(strict=True)
            if not root.is_dir():
                raise NotADirectoryError(str(root))
            if root in seen:
                continue
            seen.add(root)
            scopes.append(measure(root, depth, remaining))
        except (OSError, RuntimeError) as error:
            scopes.append(dict(root=str(path), status="unavailable", rows=[], errors=[str(error)]))
    return dict(scopes=scopes, seconds=round(time.monotonic()-started, 2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, default=1)
    parser.add_argument("--seconds", type=int, default=45)
    parser.add_argument("paths", type=Path, nargs="+")
    args = parser.parse_args()
    if args.depth < 0 or args.seconds < 1:
        parser.error("Use a non-negative depth and a time limit of at least one second.")
    print(json.dumps(inventory(args.paths, args.depth, args.seconds), indent=2))


if __name__ == "__main__":
    main()
