"""Remember cleanup locations privately. Only inspect path metadata."""

import argparse
from contextlib import closing, contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sqlite3
import stat
import subprocess


KINDS = ("scratch", "cache", "build", "evidence", "original", "environment", "tool", "state", "system", "unknown")


def repo_root(repo):
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    info = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--show-toplevel"],
        env=env, capture_output=True, check=True, timeout=8,
    )
    return Path(os.fsdecode(info.stdout.removesuffix(b"\n"))).resolve(strict=True)


def local_path(root, value):
    return Path(os.path.abspath(root / Path(value).expanduser()))


def observe(path):
    try:
        if path.resolve(strict=False) != path:
            return "link"
        info = path.lstat()
    except FileNotFoundError:
        return "missing"
    except (OSError, RuntimeError):
        return "unknown"
    return f"{info.st_dev}:{info.st_ino}:{info.st_size}:{info.st_mtime_ns}:{info.st_ctime_ns}"


@contextmanager
def database():
    base = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    folder = base / "agent-cleanup/local-map"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = folder.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ValueError("The map folder must be a private directory owned by this user.")
    fd = os.open(folder / "paths.sqlite3", os.O_NOFOLLOW | os.O_CREAT | os.O_RDWR | os.O_NONBLOCK, 0o600)
    try:
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or info.st_uid != os.getuid() or info.st_mode & 0o077):
            raise ValueError("The map must be a private file owned by this user.")
    finally:
        os.close(fd)
    with closing(sqlite3.connect(folder / "paths.sqlite3", timeout=5)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS paths (
            repo TEXT, path TEXT, kind TEXT, reason TEXT, reviewed TEXT, last_seen TEXT,
            checked_at TEXT, PRIMARY KEY (repo, path))""")
        db.execute("BEGIN IMMEDIATE")
        yield db


def checked_at():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def remember(root, values, kind, reason, *, machine=False):
    key = "machine" if machine else str(root)
    with database() as db:
        for value in values:
            path = local_path(root, value)
            current = observe(path)
            db.execute("REPLACE INTO paths VALUES (?, ?, ?, ?, ?, ?, ?)",
                       (key, str(path), kind, reason, current, current, checked_at()))


def recall(root, *, machine=False):
    key = "machine" if machine else str(root)
    result = []
    with database() as db:
        rows = db.execute("SELECT path, kind, reason, reviewed, last_seen FROM paths WHERE repo=? ORDER BY path",
                          (key,)).fetchall()
        for path, kind, reason, reviewed, last_seen in rows:
            current = observe(Path(path))
            status = current if current in ("missing", "link", "unknown") else "present"
            if status == "present" and (last_seen == "missing" or reviewed == "missing"):
                status = "returned"
                reviewed = "missing"
            elif status == "present" and current != reviewed:
                status = "changed"
            now = checked_at()
            db.execute("UPDATE paths SET reviewed=?, last_seen=?, checked_at=? WHERE repo=? AND path=?",
                       (reviewed, current, now, key, path))
            result.append(dict(path=path, kind=kind, reason=reason, status=status, checked_at=now))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--repo", type=Path)
    scope.add_argument("--machine", action="store_true", help="use the private map for this computer")
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("recall")
    add = modes.add_parser("remember")
    add.add_argument("--kind", choices=KINDS, required=True)
    add.add_argument("--reason", required=True)
    add.add_argument("paths", nargs="+")
    args = parser.parse_args()
    try:
        root = Path.home().resolve() if args.machine else repo_root(args.repo or Path.cwd())
        if args.mode == "remember":
            remember(root, args.paths, args.kind, args.reason, machine=args.machine)
        print(json.dumps(recall(root, machine=args.machine), indent=2))
    except (OSError, ValueError, sqlite3.Error, subprocess.SubprocessError) as error:
        parser.exit(2, f"Cleanup map: {error}\n")


if __name__ == "__main__":
    main()
