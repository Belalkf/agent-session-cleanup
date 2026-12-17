"""List live processes and registered Mac apps without reading command arguments."""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path


def command(*args):
    return subprocess.check_output(args, text=True, errors="replace", timeout=10,
                                   env=dict(os.environ, LC_ALL="C"))


def processes(output):
    for line in output.splitlines():
        fields = line.split(maxsplit=13)
        if len(fields) != 14:
            continue
        pid, parent, uid, group = map(int, fields[:4])
        yield dict(pid=pid, parent_pid=parent, uid=uid, group_id=group,
                   started=" ".join(fields[4:9]), cpu_percent=float(fields[9]),
                   rss_kib=int(fields[10]), state=fields[11], elapsed=fields[12],
                   executable=fields[13])


def mac_apps(output):
    for block in re.split(r"(?m)^\s*\d+\) ", output)[1:]:
        pid = re.search(r"(?m)^\s*pid\s*=\s*(\d+)", block)
        bundle = re.search(r'(?m)^\s*bundle path="([^"]+)"', block)
        if not pid or not bundle or not bundle[1].endswith(".app"):
            continue
        bundle_id = re.search(r'(?m)^\s*bundleID="([^"]+)"', block)
        kind = re.search(r'\btype="([^"]+)"', pid.string[pid.start():].splitlines()[0])
        yield dict(pid=int(pid[1]), bundle=bundle[1],
                   bundle_id=bundle_id[1] if bundle_id else None,
                   registration=kind[1] if kind else None)


def process_tree(rows, root):
    selected, pending, children = set(), [root], {}
    for row in rows:
        children.setdefault(row["parent_pid"], []).append(row["pid"])
    while pending:
        pid = pending.pop()
        if pid not in selected:
            selected.add(pid)
            pending.extend(children.get(pid, ()))
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root-pid", type=int, help="Limit results to this live process and descendants")
    args = parser.parse_args()
    if not hasattr(os, "getuid"):
        parser.error("Use a supported POSIX shell and ps on macOS, Linux or WSL.")
    fields = "pid=,ppid=,uid=,pgid=,lstart=,pcpu=,rss=,stat=,etime=,comm="
    rows = [row for row in processes(command("ps", "-axww", "-o", fields))
            if row["uid"] == os.getuid()]
    if args.root_pid is not None:
        if not any(row["pid"] == args.root_pid and not row["state"].startswith("Z") for row in rows):
            parser.error("Root PID is absent, exited or owned by another user.")
        selected = process_tree(rows, args.root_pid)
        rows = [row for row in rows if row["pid"] in selected]
    apps, app_status = [], "unavailable on this platform"
    if sys.platform == "darwin" and Path("/usr/bin/lsappinfo").is_file():
        try:
            pids = {row["pid"] for row in rows if not row["state"].startswith("Z")}
            apps = [app for app in mac_apps(command("/usr/bin/lsappinfo", "list"))
                    if app["pid"] in pids]
            app_status = "registered applications, window visibility unknown"
        except (OSError, subprocess.SubprocessError):
            app_status = "application listing failed"
    print(json.dumps(dict(platform=sys.platform, app_status=app_status,
                          apps=apps, processes=rows), indent=2))


if __name__ == "__main__":
    main()
