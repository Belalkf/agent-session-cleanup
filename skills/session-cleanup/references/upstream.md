# Upstream scan and apply

The bundled `agent_cleanup.py` is unchanged from [agent-cleanup](https://github.com/luchasarie/agent-cleanup/tree/8f8d610937d0af4d603cfb589470fc48b59fc5bc), under the bundled MIT license.

For a broader audit the user requested, pass explicit repos or roots and a category. Git fetch, remote refs, agent logs, Trash, and system caches change the scope. Only include the categories and switches the request covers.

For branch cleanup, use the [Git branch rules](storage.md#git-branch-cleanup). Prove that the target contains the work and retire the redundant pointers. An artifact scan cannot establish that a branch is safe to remove.

```sh
python3 <skill>/scripts/agent_cleanup.py scan --repo <checkout> --only artifacts --json
python3 <skill>/scripts/agent_cleanup.py apply <reviewed-ids> --dry-run
```

- One upstream plan lives under `${XDG_STATE_HOME:-$HOME/.local/state}/agent-cleanup/`. Set a new private `XDG_STATE_HOME` per job and use it for both commands. Run the scan outside the target. An upstream `artifacts` scan considers linked worktrees and can group several paths per ID.
- Treat `REMOVE` as a lead. Reject any group that contains protected evidence, active work, changed or returned paths, or any location outside the authorized scope. The JSON shows every path. Review directory contents and open files separately. The upstream check for artifacts uses process working directories and the project's age, so check changes within the actual targets too.
- `KEEP-ACTIVE` and `SKIP` stay in place. Only apply the exact IDs whose complete sets are verified and approved. Preview them first. Keep `--recommended`, `--force`, and `--remote` out of a routine workspace cleanup.
- Review the command results and actual paths afterward. Upstream sizes and free-space numbers are estimates. Before and after volume free space gives an observed change, which can include other activity. Keep approved copies and evidence in the repo’s own routes. Clean the temporary plan once the job is done.
