"""Resolve native clients and npm entry points without a command shell."""
from pathlib import Path
import sys

WINDOWS = sys.platform == "win32"
import shutil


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
