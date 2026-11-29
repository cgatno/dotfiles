"""Exercise update control flow with fake executables, never real updaters."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FISH = shutil.which("fish")


class DevupdateTests(unittest.TestCase):
    def update(self, platform="Darwin", fail="", optional=True):
        with tempfile.TemporaryDirectory(prefix="devupdate-test-") as temp:
            directory = Path(temp)
            log = directory / "commands"
            commands = ["mise", "fisher", "uname"]
            commands += ["brew"] if platform == "Darwin" else ["sudo", "apt-get", "chezmoi"]
            if optional:
                commands += ["claude", "codex", "gcloud", "nvim"]
            for name in commands:
                path = directory / name
                path.write_text('''#!/bin/sh
name=${0##*/}
if [ "$name" = uname ]; then printf '%s\\n' "$TEST_PLATFORM"; exit 0; fi
invocation="$name $*"
printf '%s\\n' "$invocation" >> "$TEST_LOG"
if [ "$invocation" = "$TEST_FAIL" ]; then exit 42; fi
''')
                path.chmod(0o755)
            env = {**os.environ, "PATH": temp, "TEST_LOG": str(log),
                   "TEST_FAIL": fail, "TEST_PLATFORM": platform,
                   "XDG_CONFIG_HOME": str(directory / "config"),
                   "XDG_DATA_HOME": str(directory / "data")}
            result = subprocess.run(
                [FISH, "--no-config", "-c", 'source "$argv[1]"; devupdate',
                 "--", str(ROOT / "private_dot_config/private_fish/functions/devupdate.fish")],
                env=env, capture_output=True, text=True,
            )
            return result, log.read_text().splitlines()

    def test_success(self):
        result, commands = self.update()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("mise upgrade --global", commands)
        self.assertIn("brew cleanup", commands)

    def test_refresh_failure_skips_upgrade_but_continues_other_tools(self):
        result, commands = self.update(fail="brew update")
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("brew upgrade -y", commands)
        self.assertNotIn("brew cleanup", commands)
        self.assertIn("fisher update", commands)
        self.assertIn("Update failed: brew update", result.stderr)

    def test_plugin_failure_returns_failure(self):
        result, _ = self.update(fail="nvim --headless +Lazy! sync +qa")
        self.assertEqual(result.returncode, 1)
        self.assertIn("lazy.nvim sync", result.stderr)

    def test_mise_failure_does_not_stop_optional_updates(self):
        result, commands = self.update(fail="mise upgrade --global")
        self.assertEqual(result.returncode, 1)
        self.assertIn("mise upgrade", result.stderr)
        self.assertIn("codex update", commands)

    def test_linux_upgrade_failure_skips_autoremove(self):
        result, commands = self.update(platform="Linux", fail="sudo apt-get upgrade -y")
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("sudo apt-get autoremove -y", commands)
        self.assertIn("chezmoi upgrade", commands)
        self.assertIn("mise upgrade --global", commands)

    def test_optional_tools_can_be_absent(self):
        result, commands = self.update(optional=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("codex update", commands)


if __name__ == "__main__":
    unittest.main()
