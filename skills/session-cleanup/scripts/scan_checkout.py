"""Preview build artifacts in one checkout using the agent-cleanup scanner."""

import argparse
import json
from pathlib import Path
import sqlite3
import subprocess

import agent_cleanup
from repo_map import recall, repo_root


HOLD = {"evidence", "original", "build", "environment", "tool", "state", "system", "unknown"}


def overlaps(folder, path):
    return folder.is_relative_to(path) or path.is_relative_to(folder)


def preview(root, stale_days):
    known = recall(root)
    working = agent_cleanup.process_cwds()
    candidates = []
    reason = "scanned"
    if working is None:
        reason = "process check unavailable; held all paths"
    elif agent_cleanup.in_use(str(root), working):
        reason = "checkout in use; held all paths"
    else:
        opts = argparse.Namespace(stale_days=stale_days)
        for item in agent_cleanup.artifact_items(root, True, opts, working):
            for value in item["paths"]:
                path = Path(value)
                if (path / ".git").exists() or repo_root(path.parent) != root:
                    continue
                holds = [row for row in known if overlaps(path, Path(row["path"]))
                         and (row["kind"] in HOLD or row["status"] != "present")]
                candidates.append(dict(path=value, upstream_class=item["class"],
                                       allocated_bytes=agent_cleanup.du(value), holds=holds))
    return dict(checkout=str(root), result=reason, candidates=candidates, remembered=known)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--stale-days", type=int, default=14)
    args = parser.parse_args()
    if args.stale_days < 0:
        parser.error("--stale-days must be non-negative")
    try:
        print(json.dumps(preview(repo_root(args.repo), args.stale_days), indent=2))
    except (OSError, ValueError, sqlite3.Error, subprocess.SubprocessError) as error:
        parser.exit(2, f"Cleanup preview: {error}\n")


if __name__ == "__main__":
    main()
