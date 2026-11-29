#!/usr/bin/env python3
"""Offline validation; never apply dotfiles or execute installation scripts."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]


def run(*args, **kwargs):
    return subprocess.run(args, cwd=ROOT, check=True, text=True, **kwargs)


with tempfile.TemporaryDirectory(prefix="dotfiles-check-") as temp:
    config = Path(temp) / "chezmoi.toml"
    config.write_text('[data]\ngitEmail = "test@example.com"\n')
    for osname in ("darwin", "linux"):
        def render(path):
            return run(
                "chezmoi", "--config", str(config), "--source", str(ROOT),
                "--override-data", json.dumps({"chezmoi": {"os": osname}}),
                "execute-template", "--file", str(path), capture_output=True,
            ).stdout

        for path in sorted((ROOT / ".chezmoiscripts").glob("*.tmpl")):
            script = render(path)
            if script.strip():
                run("sh", "-n", input=script)
                run("shellcheck", "--shell=sh", "-", input=script)
        tomllib.loads(render(ROOT / "private_dot_config/mise/config.toml.tmpl"))
        gitconfig = Path(temp) / "gitconfig"
        gitconfig.write_text(render(ROOT / "dot_gitconfig.tmpl"))
        run("git", "config", "--file", str(gitconfig), "--list", stdout=subprocess.DEVNULL)
        render(ROOT / ".chezmoiignore")
        print(f"{osname}: templates, shell scripts, mise TOML, Git config OK", flush=True)

for path in (ROOT / "private_dot_config").rglob("*.toml"):
    tomllib.loads(path.read_text())
for path in (ROOT / "private_dot_config").rglob("*.fish"):
    run("fish", "--no-config", "--no-execute", str(path))
for path in (ROOT / "private_dot_config/nvim").rglob("*.lua"):
    run("luac", "-p", str(path))
json.loads((ROOT / "private_dot_config/nvim/create_lazy-lock.json").read_text())
run(sys.executable, "-m", "unittest", "discover", "-s", "tests")
print("Config syntax and update regression tests OK")
