# Open apps and processes

Capture a read-only snapshot before closeout, then repeat it after stopping an owned job.

```sh
python3 <skill>/scripts/runtime_inventory.py
python3 <skill>/scripts/runtime_inventory.py --root-pid <known-live-job-pid>
```

The snapshot lists current-user processes on macOS, Linux and WSL. macOS also lists apps registered with Launch Services. A registered app may have zero visible windows. WSL reports Linux processes inside WSL. Check native Windows apps separately when a Windows job is in scope. Use the VM, browser or capture controller to check activities that a process snapshot cannot identify.

- Compare PID, start time, executable, parent and recorded job owner. Use CPU and memory only as clues. An app launched through a system service can outlive its original parent. Check earlier receipts for detached work.
- Use the supported Quit or Stop action for finished owned jobs. Check for saved work or other sessions before closing a shared app. If a process needs TERM, recheck its exact identity and ownership immediately before signalling. Recheck each retained child independently after Stop. A zombie is already exited. Never stop a shared or unknown process based on this list.
- The script is read-only and omits command arguments. Its output can still contain private paths and app information. Keep live inventories, job IDs and private maps local. Share only synthetic examples or a summary.
