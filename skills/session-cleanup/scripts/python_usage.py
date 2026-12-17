"""Find Python packages that provide selected imports or console commands."""

import argparse
from importlib import metadata
import json
import re
import sys


def canonical(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def imports_for(dist):
    listed = (dist.read_text("top_level.txt") or "").split()
    if listed:
        return set(listed)
    result = set()
    for path in dist.files or []:
        if not path.parts:
            continue
        top = path.parts[0]
        if len(path.parts) > 1 and top.isidentifier():
            result.add(top)
        elif len(path.parts) == 1 and path.suffix in (".py", ".so", ".pyd"):
            result.add(top.split(".")[0])
    return result


def usage(modules, commands, names):
    requested_names = {canonical(name) for name in names}
    dependants = {}
    providers = []
    for dist in metadata.distributions():
        name = dist.metadata.get("Name")
        if not name:
            continue
        matching_imports = sorted(modules & imports_for(dist)) if modules else []
        matching_commands = sorted(commands & {entry.name for entry in dist.entry_points
                                                if entry.group == "console_scripts"}) if commands else []
        if matching_imports or matching_commands or canonical(name) in requested_names:
            providers.append(dict(name=name, version=dist.version, imports=matching_imports,
                                  commands=matching_commands))
        for requirement in dist.requires or []:
            required_name = re.match(r"[a-zA-Z0-9_.-]+", requirement)
            if required_name:
                dependants.setdefault(canonical(required_name[0]), set()).add(name)
    for row in providers:
        row["possible_dependants"] = sorted(dependants.get(canonical(row["name"]), ()))
    return sorted(providers, key=lambda row: row["name"].lower())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--import", dest="modules", action="append", default=[])
    parser.add_argument("--command", action="append", default=[])
    parser.add_argument("--package", action="append", default=[])
    args = parser.parse_args()
    if not (args.modules or args.command or args.package):
        parser.error("Choose an import, command, or package to check.")
    modules = {name.split(".")[0] for name in args.modules}
    print(json.dumps(dict(interpreter=sys.executable, prefix=sys.prefix,
                          providers=usage(modules, set(args.command), args.package)), indent=2))


if __name__ == "__main__":
    main()
