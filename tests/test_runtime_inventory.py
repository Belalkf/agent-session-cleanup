"""Check read-only process inventory without touching unrelated processes."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/session-cleanup/scripts/runtime_inventory.py'
spec = importlib.util.spec_from_file_location('runtime_inventory', SCRIPT)
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)


class RuntimeInventoryTests(unittest.TestCase):
    def test_registered_apps_are_distinct_from_background_executables(self):
        fixture = '''
 1) "Sample Editor" ASN:0x0-123:
    bundleID="example.editor"
    bundle path="/Applications/Sample Editor.app"
    pid = 123 type="Foreground"
 2) "worker" ASN:0x0-456:
    bundle path="/usr/bin/worker"
    pid = 456 type="BackgroundOnly"
'''
        self.assertEqual(list(runtime.mac_apps(fixture)), [
            dict(pid=123, bundle='/Applications/Sample Editor.app',
                 bundle_id='example.editor', registration='Foreground'),
        ])

    def test_selects_descendants_and_keeps_paths_with_spaces(self):
        rows = list(runtime.processes(
            '10 1 500 10 Wed Dec 16 01:02:03 2026 0.1 16 S 00:01 /Example App/editor\n'
            '11 10 500 10 Wed Dec 16 01:02:03 2026 0.1 16 S 00:01 worker\n'
            '12 1 500 12 Wed Dec 16 01:02:03 2026 0.1 16 S 00:01 unrelated\n'))
        self.assertEqual(rows[0]['executable'], '/Example App/editor')
        self.assertEqual(runtime.process_tree(rows, 10), {10, 11})

    def test_real_child_is_visible_without_arguments_and_then_exits(self):
        child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(20)'])
        try:
            result = subprocess.check_output(
                [sys.executable, str(SCRIPT), '--root-pid', str(os.getpid())], timeout=15)
            row, = [item for item in json.loads(result)['processes'] if item['pid'] == child.pid]
            self.assertEqual(row['parent_pid'], os.getpid())
            self.assertNotIn('sleep(20)', json.dumps(row))
        finally:
            if child.poll() is None:
                child.terminate()
            child.wait(timeout=5)
        result = subprocess.run([sys.executable, str(SCRIPT), '--root-pid', str(child.pid)],
                                capture_output=True, text=True, timeout=15)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Root PID is absent', result.stderr)


if __name__ == '__main__':
    unittest.main()
