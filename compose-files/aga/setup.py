#!/usr/bin/env python3

import os
import pathlib
import subprocess
import sys

NODE_VERSION = "24"
FNM_DIR = pathlib.Path.home() / ".local/share/fnm"


def main():
    # Install base tools
    _ = run_verbose(
        [
            "pacman",
            "-Syu",  # -Sy alone is a partial upgrade on a rolling distro
            "--noconfirm",
            "git",
            "curl",
            "wget",
            "neovim",
            "base-devel",
            "poppler",
            "zsh",
            "bash",
            "unzip",
            "zip",
            "tar",
            "ripgrep",
            "ca-certificates",
            "chromium",
        ]
    )

    # chsh refuses to prompt for the user non-interactively, pass it explicitly
    _ = run_verbose(["chsh", "-s", "/bin/zsh", "root"])

    # Install programming languages
    _ = run_verbose(["pacman", "-Syu", "--noconfirm", "go"])
    # rustup's installer errors out unless defaults are accepted with -y
    _ = run_verbose(
        "curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y"
    )
    _ = run_verbose("curl -LsSf https://astral.sh/uv/install.sh | sh")
    install_node()
    _ = run_verbose("curl -fsSL https://bun.com/install | bash")

    # Install util tools
    _ = run_verbose(
        "/root/.local/bin/uv tool install --python 3.12 stealth-chrome-devtools-mcp==2.1.1 "
    )
    # The container has no desktop session, so a headed spawn_browser() (the
    # tool default) raises "cannot display a window". Make headless the
    # default in the installed package instead (the container is headless by
    # design; chromium is picked up automatically as the browser).
    _ = patch_stealth_mcp_headless_default()

    node_bin = FNM_DIR / "aliases/default/bin"
    _ = run_verbose(
        ["npm", "install", "-g", "--ignore-scripts", "@earendil-works/pi-coding-agent"],
        env={**os.environ, "PATH": f"{node_bin}:{os.environ['PATH']}"},
    )

    _ = run_verbose(
        ["npm", "install", "-g", "@getpaseo/cli"],
        env={**os.environ, "PATH": f"{node_bin}:{os.environ['PATH']}"},
    )


def patch_stealth_mcp_headless_default():
    site_packages = (
        pathlib.Path.home()
        / ".local/share/uv/tools/stealth-chrome-devtools-mcp"
        / "lib/python3.12/site-packages/stealth_chrome_devtools_mcp"
    )
    edits = [
        (
            site_packages / "embedded" / "models.py",
            'headless: bool = Field(default=False, description="Run browser in headless mode")',
            'headless: bool = Field(default=True, description="Run browser in headless mode")',
        ),
        (
            site_packages / "embedded" / "server.py",
            "    headless: bool = False,",
            "    headless: bool = True,",
        ),
    ]
    for path, old, new in edits:
        text = path.read_text(encoding="utf-8")
        if new in text:
            continue
        if old not in text:
            sys.exit(
                f"stealth-chrome-devtools-mcp patch target not found in {path}; "
                "the pinned version may have changed upstream"
            )
        path.write_text(text.replace(old, new, 1), encoding="utf-8")
        _ = print(f"patched {path}: headless default -> True")


def install_node():
    _ = run_verbose(
        f"curl -fsSL https://fnm.vercel.app/install | bash -s -- --skip-shell --install-dir {FNM_DIR}"
    )
    fnm_dir = str(FNM_DIR)
    with open(
        os.path.join(pathlib.Path.home(), ".zshrc"), "a", encoding="utf-8"
    ) as zsh_file:
        # extra lines are added just to make sure we are not appending to the last line
        _ = zsh_file.write("\n\n" + fnm_zsh_template(fnm_dir))
    fnm_bin = os.path.join(fnm_dir, "fnm")
    _ = run_verbose([fnm_bin, "install", NODE_VERSION])
    # `default` persists; `use` only mutates a per-process multishell dir and
    # is a no-op here since every RUN/invocation is a fresh process.
    _ = run_verbose([fnm_bin, "default", NODE_VERSION])


def fnm_zsh_template(fnm_dir: str) -> str:
    return f"""FNM_PATH="{fnm_dir}"
if [ -d "$FNM_PATH" ]; then
  export PATH="$FNM_PATH:$PATH"
  eval "$(fnm env)"
fi"""


def run_verbose(cmd: list[str] | str, env: dict[str, str] | None = None):
    result = subprocess.run(
        cmd,
        stdout=sys.stdout,
        stderr=sys.stderr,
        shell=isinstance(cmd, str),
        env=env,
    )
    if result.returncode != 0:
        sys.exit(
            f"command failed ({result.returncode}): {cmd if isinstance(cmd, str) else ' '.join(cmd)}"
        )


if __name__ == "__main__":
    main()
