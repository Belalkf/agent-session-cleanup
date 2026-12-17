# Review Mac storage

Recall the private machine map first. Start a broad review with the directories the user named, even when they fall outside a checkout. Measure folder allocations with the system disk-use command. Keep the report private and include access errors and time limits.

```sh
python3 <skill>/scripts/repo_map.py --machine recall
python3 <skill>/scripts/storage_inventory.py --seconds 60 --depth 1 \
  "$HOME/Library/Application Support" "$HOME/Library/Caches" "$HOME/.local" "$HOME/.codex"
python3 <skill>/scripts/repo_map.py --machine remember --kind state \
  --reason 'Keep browser profiles and saved settings' "$HOME/Library/Application Support/Browser"
```

For a broad Mac sweep, check the home root, the rest of the user Library, the shared and per-user temp roots, `/private`, `/Library`, `/System/Library`, and active package manager roots. These trees can overlap or have aliases. Use exact roots and smaller batches for directories that time out. Skip inaccessible sections and show what could not be measured.

| Location | How to review it |
| --- | --- |
| Application Support and containers | Check the specific app or tool owner. Keep profiles, databases, offline copies, local projects, and settings. Review known rebuildable subfolders one at a time. |
| Temporary and project folders | Check for Git data, retained files, the owner and current processes. A temp name or old date only helps find a path. |
| Codex and local tool folders | Preserve active worktrees, history, retained output, installed skills, and live environments. Check the owning tool before proposing any cache or old build. |
| System and shared folders | Keep system-managed state. Use read-only measurements and the tool's supported cleanup method for any approved change. |

Use the map for location, purpose, and current metadata. Store measured sizes in the dated inventory. Parent and child sizes overlap, and APFS clones can share blocks. Report candidate size and confirmed space recovered as separate numbers.

## Git branch cleanup

When the user authorizes branch cleanup, remove merged branch names once their work is verified in the current target branch. Fetch and compare exact tips, open pull requests, protections, and linked worktrees. Confirm ancestry or verify that the complete change is already present after a squash or cherry-pick. A large behind count means the branch needs updates from the target; check its ahead count to find work that still needs review. `git branch --no-merged main` checks local branches. GitHub lists remote branches, including merged pointers.

Retire redundant remote pointers even when a local checkout still uses the branch, after checking that the target contains both tips. Keep that local checkout and its branch intact while anyone uses them. Remove redundant local branches with Git's normal safe deletion after checking linked worktrees. Keep default and protected refs, open PR branches, unique work, and named recovery or release refs. Record exact tips, use a compare-and-delete guard for remote changes, and verify both branch lists afterward.

Deleting a merged branch name tidies the branch list. Its commits remain reachable from the target, so count any disk savings separately. Worktrees, build outputs, caches, history, and tags require their own reviews.
