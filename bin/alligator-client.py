"""Resolve native clients and npm entry points without a command shell."""
import os
import re
import shutil
import subprocess
from pathlib import Path
import sys

WINDOWS = sys.platform == "win32"


def client_command(client, *args):
    if client not in ("codex", "claude"):
        raise ValueError("Unknown client.")
    executable = shutil.which(client)
    if WINDOWS:
        executable = shutil.which(client + ".exe") or executable
    if not executable:
        raise FileNotFoundError("Client CLI is unavailable.")
    path = Path(executable)
    if WINDOWS and path.suffix.lower() in (".cmd", ".bat", ".ps1"):
        # Standard global npm layout. Keep JSON and paths as individual argv items.
        relative = ("@openai/codex/bin/codex.js" if client == "codex"
                    else "@anthropic-ai/claude-code/cli.js")
        script = path.parent / "node_modules" / relative
        node = shutil.which("node.exe")
        if not node or not script.is_file():
            raise FileNotFoundError("Install the native client or repair its npm installation.")
        return [node, str(script), *args]
    return [executable, *args]


def installer_command(client):
    if WINDOWS:
        return f".\\bin\\install-alligator-ai.ps1 -Client {client}"
    return f"bash bin/install-alligator-ai.sh --client {client}"


def require_local_runtime(runtime="auto"):
    # Positive signals only. A Linux shell, SSH or WSL alone does not imply cloud.
    if runtime == "cloud" or any(os.getenv(key, "").lower() in {"1", "true", "yes"}
           for key in ("CLAUDE_CODE_REMOTE", "CODEX_CLOUD", "CODEX_CLOUD_TASK")):
        sys.exit("Cloud session detected. Local setup skipped. Connect https://alligatorcrm.com/mcp "
                 "in this workspace and enable the three Skills there. For Claude use "
                 "https://claude.ai/customize/connectors. Verify get_current_account in that session.")


def mac_ancestor():
    # Inspect only the parent chain. Never log command lines or read process environments.
    pid = os.getppid()
    for _ in range(16):
        if pid <= 1:
            break
        row = subprocess.check_output(
            ["/bin/ps", "-ww", "-p", str(pid), "-o", "ppid=,comm="],
            text=True, stderr=subprocess.DEVNULL, timeout=2).strip()
        parent, executable = row.split(None, 1)
        if Path(executable).name.lower() in ("codex", "claude"):
            yield pid, executable
        pid = int(parent)


def desktop_codex():
    if sys.platform != "darwin":
        return None
    try:
        for pid, executable in mac_ancestor():
            if not executable.endswith((".app/Contents/Resources/codex",
                                        ".app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex")):
                continue
            if not Path(executable).is_absolute() or not os.access(executable, os.X_OK):
                sys.exit("Cannot verify the active desktop Codex executable. Setup paused.")
            # Only propagate the observed boolean. Never copy unrelated arguments.
            args = subprocess.check_output(
                ["/bin/ps", "-ww", "-p", str(pid), "-o", "command="],
                text=True, stderr=subprocess.DEVNULL, timeout=2)
            flags = re.findall(r"(?:^|\s)(?:-c\s+|--config[=\s]+)features\.secret_auth_storage=(true|false)(?=\s|$)", args)
            if "features.secret_auth_storage" in args and len(flags) != 1:
                sys.exit("Ambiguous desktop OAuth storage setting. Setup paused.")
            return [executable] + (["-c", "features.secret_auth_storage=" + flags[0]] if flags else [])
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    return None


def resolve_client(client, runtime="auto"):
    """Resolve once so the live check and any interactive login use one launch prefix."""
    prefix = None
    if client == "codex" and runtime != "cli":
        prefix = desktop_codex()
        if prefix:
            print("Codex desktop client detected." + (" Matching its OAuth storage flag." if len(prefix) > 1 else ""), flush=True)
        elif runtime == "desktop" and sys.platform == "darwin":
            sys.exit("Desktop Codex could not be identified. Use the app's MCP settings for sign-in.")
    if not prefix:
        prefix = client_command(client)
        label = "Claude Code" if client == "claude" else "Codex"
        print(f"Using local {label} CLI. Desktop session verification pending.", flush=True)

    def command(*args):
        return [*prefix, *args]
    return command
