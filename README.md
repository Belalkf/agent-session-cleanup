# Agent Session Cleanup

Find leftover apps, workers and build files after an agent session. Check what still belongs to active work before closing or removing anything.

This skill extends [agent-cleanup](https://github.com/luchasarie/agent-cleanup). It includes the upstream disk scanner and adds a read-only runtime inventory, local project maps, a scoped artifact preview, storage summaries and a Python tool-usage checker.

## Install in Codex

Copy the skill into a project to use it there. Run these commands from that project. The second command refuses to overwrite an existing installation.

```sh
git clone https://github.com/Belalkf/agent-session-cleanup.git /tmp/session-cleanup-source
mkdir -p .agents/skills
test ! -e .agents/skills/session-cleanup && cp -R /tmp/session-cleanup-source/skills/session-cleanup .agents/skills/
```

Ask Codex to use `$session-cleanup` at the end of a run. For example, “Inventory the processes and build copies from this run. Close the finished test app and show me what can be removed.”

You can also run the inventory without an agent from this repository:

```sh
python3 skills/session-cleanup/scripts/runtime_inventory.py
```

Use `--root-pid` with a known live job PID to focus on its descendants. On macOS, the output includes registered apps. Linux and WSL report POSIX processes. The inventory performs no process or file changes. The bundled upstream scanner has its own separately reviewed apply command.

## Requirements and limits

Use Python 3.9+, Git and lsof on macOS, Linux or WSL. The app list on macOS does not establish that an app has a visible window. The process tree does not establish ownership of a detached worker. Leave shared or uncertain processes alone. Keep real snapshots private because they can contain app and path information.

For feedback, use [GitHub issues](https://github.com/Belalkf/agent-session-cleanup/issues). See [SECURITY.md](SECURITY.md) for private vulnerability reporting.

## License

The original skill instructions, references and helper scripts listed in [LICENSE](LICENSE) use MIT NON-AI. Earlier releases keep their MIT terms. The bundled scanner and other upstream material keep the [upstream MIT license](LICENSE-UPSTREAM); see the [source revision](https://github.com/luchasarie/agent-cleanup/tree/8f8d610937d0af4d603cfb589470fc48b59fc5bc). The [license template](LICENSE-TEMPLATE) keeps its author's notice.
