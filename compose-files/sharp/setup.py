#!/usr/bin/env python3

import os
import pathlib
import subprocess
import sys

NODE_MAJOR = "24"


def main():
    # Install base tools
    _ = run_verbose(
        [
            "pacman",
            "-Sy",
            "--noconfirm",
            "git",
            "curl",
            "wget",
            "neovim",
            "base-devel",
            "poppler",
            "zsh",
            "bash",
        ]
    )

    _ = run_verbose(["chsh", "-s", "/bin/zsh"])

    # Install programming languages
    _ = run_verbose(["pacman", "-Sy", "go"])
    _ = run_verbose("curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh")
    install_node()
    _ = run_verbose("curl -fsSL https://bun.com/install | bash")

    # Install util tools
    _ = run_verbose(
        ["npm", "install", "-g", "--ignore-scripts", "@earendil-works/pi-coding-agent"]
    )


def install_node():
    _ = run_verbose(
        "curl -fsSL https://fnm.vercel.app/install | bash -s -- --skip-shell"
    )
    fnm_dir = os.path.join(pathlib.Path.home(), ".local/share/fnm")
    with open(
        os.path.join(pathlib.Path.home(), ".zshrc"), "a", encoding="utf-8"
    ) as zsh_file:
        # extra lines are added just to make sure we are not appending to the last line
        _ = zsh_file.write("\n\n" + fnm_zsh_template(fnm_dir))
    fnm_bin = os.path.join(fnm_dir, "fnm")
    _ = run_verbose([fnm_bin, "install", NODE_MAJOR])
    _ = run_verbose([fnm_bin, "default", NODE_MAJOR])
    _ = run_verbose([fnm_bin, "use", NODE_MAJOR])


def fnm_zsh_template(fnm_dir: str) -> str:
    return f"""FNM_PATH="{fnm_dir}"
if [ -d "$FNM_PATH" ]; then
  export PATH="$FNM_PATH:$PATH"
  eval "`fnm env`"
fi"""


def run_verbose(cmd: list[str] | str):
    return subprocess.run(
        cmd, stdout=sys.stdout, stderr=sys.stderr, shell=isinstance(cmd, str)
    )


def run(cmd: str | list[str], check: bool = True, env: dict[str, str] | None = None):
    print("+", " ".join(cmd))
    return subprocess.run(
        cmd,
        shell=isinstance(cmd, str),
        check=check,
        env=env,
        stdout=sys.stdout,
        stderr=sys.stderr,
    )


if __name__ == "__main__":
    main()
