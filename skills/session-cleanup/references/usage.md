# Check whether installed tools are still used

Start with an inventory and keep the result advisory. Trace the exact executable, package, app, or environment, then check what depends on it. If the answer is unclear, name the possible consumer and ask whether that workflow is still needed. Keep removals subject to separate approval.

| Item | Read-only checks |
| --- | --- |
| Terminal command | In the user's shell, use `type -a NAME` and check executable links and shebangs. Identify the owner such as Homebrew, a Python environment, npm, or a hand-installed script. Compare project recipes, agent skills, shell startup files, local jobs, plug-ins, and running processes. Review only references to named tools. |
| Homebrew formula | Check the local Cellar receipts for install intent and installed dependants. With working Brew metadata, `brew uses --installed --recursive FORMULA` also helps. A leaf can be a direct command used outside the package manager. Some Brew commands can fetch metadata or tap a repo. Prefer local receipts for an offline review. |
| Python import, console command, or package | Use the specific trusted interpreter and inspect distribution metadata. Compare build files, lockfiles, scripts, optional features, plug-ins and tests. An import can have a different name from its package, and console commands can use a package with no direct import in the app. |
| Python or Conda environment | Identify interpreter paths in launch jobs, shebangs, shell setup, project build scripts and installed skills. Check running processes. Verify an existing replacement and the rebuild inputs before considering removal. |
| Mac app | Compare bundle ID, version, current processes, automation, default handlers, actual workflows and any unique profiles or local data. Spotlight's last-used date is optional and incomplete. Group overlapping apps as review candidates. |

For a named Python import, distribution, or console command:

```sh
<trusted-environment>/bin/python -I <skill>/scripts/python_usage.py --import fitz --command pytest
```

The helper reads metadata without importing the named modules or running their entry points. Dependency results include optional requirements. They are leads to verify in the selected interpreter. Use its `python -m pip inspect` for more detail when available. Skip raw shell history and environment dumps, which can expose secrets and cannot establish usage. Keep new commands, packages, apps and envs out of routine artifact-removal plans.
