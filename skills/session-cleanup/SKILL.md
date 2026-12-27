---
name: session-cleanup
description: Clean up after agent sessions. Audit running apps and processes, scratch files, build outputs, caches, worktrees, old backups, and redundant Git branches. Reuse private maps for the computer or a checkout. Check usage for redundant Mac apps, commands, packages, imports, or environments.
license: See LICENSE and LICENSE-UPSTREAM
---

# Session Cleanup

Use Python 3.9+, Git, and lsof on macOS, Linux, or WSL.

Start with the exact checkout or locations in the request. Read its build, scratch, and evidence rules. Look up earlier decisions before searching again. A map entry is a lead. It never gives permission to delete.

```sh
python3 <skill>/scripts/repo_map.py --repo <checkout> recall
python3 <skill>/scripts/scan_checkout.py --repo <checkout>
```

Run the checkout preview from outside the target checkout. It uses the upstream artifact scanner within that checkout and lists known paths, including external ones, separately. A broader upstream scan can include every linked worktree even with `--repo`. Read [upstream scan and apply](references/upstream.md) when needed. For commands, libraries, environments, or Mac apps, read [usage checks](references/usage.md).

## Close a session

Run this section when an entire session ends, including before pausing a goal. Cover work started by this session and earlier agents in scope. Use job records, peer claims, and operating system checks to confirm which resources belong to finished work.

1. Use [the runtime inventory](references/runtime.md) to list open apps and processes. Include temporary apps, test windows, virtual machines, browser runs, captures, workers, child processes, and their scratch paths. Match each live process to an exact PID, executable, parent or launch record, and job. Check whether another active job uses it.
2. Use the supported Quit or Stop first. If an owned process stays up, recheck its PID and executable before sending TERM. Verify exit, child exit, and released claims. Leave shared services, active peer work, user apps, and uncertain processes in place. Follow the platform rules for Computer Use.
3. Preview and remove verified disposable files and abandoned scratch from finished jobs. Keep handoff material, useful evidence, and work needed to resume. Verify cleanup after stopping the apps that used those paths. Record survivors and why they were kept.

## Check storage

For home, app storage, or whole-Mac requests, start with the [storage inventory](references/storage.md). Use the machine map for shared and system locations, and the checkout map for project scratch and evidence.

For authorized branch cleanup, retire each redundant branch once its work is verified in the target branch. Use the [branch rules in the storage guide](references/storage.md#git-branch-cleanup) for local and GitHub pointers and linked checkouts.

After you verify a new location or retention reason, record it for the next cleanup. Use exact paths and short evidence notes. Retain the locations of missing items when they may come back.

```sh
python3 <skill>/scripts/repo_map.py --repo <checkout> remember \
  --kind evidence --reason 'Keep the release test report' path/to/report
```

Recheck returned and changed paths from scratch. Use the current owner, worktree and Git state, open files and working directories, build and launch references, and the purpose of the current contents. Use a package or build record to verify what can be replaced. Age, Git ignore, and tool output alone cannot establish that a path is disposable. Preserve originals, active work, daily builds, rollback copies, required fixtures, and retained evidence.

Preview exact paths and sizes before any removal. For anything still uncertain, keep it and ask a focused question if the answer would change the result. For approved removals, recheck scope, changes and activity immediately before acting. Avoid grouped deletion if any path in the group is unverified. Report what was removed, measured space recovered, and what was kept. Moving files to same-volume Trash frees no disk space until it is emptied.
