"""Configure Alligator Pricing MCP using the native client and its browser OAuth flow."""
from contextlib import contextmanager
import argparse
import errno
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile

PACKAGE = Path(__file__).resolve().parents[1]
PLUGIN = PACKAGE / "plugins/alligator-ai"
SERVER = "alligator-pricing"
URL = "https://heyalligator.ai/mcp"
helpers = runpy.run_path(str(Path(__file__).with_name("alligator-client.py")))
installer_command = helpers["installer_command"]


def check_local_access(result):
    # Never echo CLI diagnostics, which may include private configuration.
    if result.returncode and re.search(
            r"\b(?:EACCES|EPERM|EROFS)\b|operation not permitted|read-only file system|"
            r"access is denied|\[WinError 5\]|permission denied(?:\s*$|: /| /| \(os error 13\))",
            result.stderr + result.stdout, re.I):
        raise PermissionError()


def status(client, command, *, removing=False):
    args = command("mcp", "get", SERVER)
    if client == "codex":
        args.append("--json")
    result = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=45)
    check_local_access(result)
    if result.returncode:
        if re.search(r"no .*server .*found|no server named|not found|does not exist",
                     result.stderr + result.stdout, re.I):
            return "absent"
        sys.exit("Cannot inspect the MCP configuration. Check the CLI version.")
    if client == "codex":
        config = json.loads(result.stdout)
        transport = config["transport"]
        if (transport.get("url") == URL and config.get("enabled", True)
                and not transport.get("bearer_token_env_var")
                and (config.get("oauth") or {}).get("client_id", "alligator-mcp-codex") == "alligator-mcp-codex"):
            return "configured"
    else:
        fields = dict(line.strip().split(": ", 1) for line in result.stdout.splitlines() if ": " in line)
        if fields.get("URL") in (URL, URL + " (HTTP)") and fields.get("Scope", "").lower().startswith("user"):
            if removing:
                return "configured"
            state = fields.get("Status", "")
            if re.fullmatch(r"[^a-zA-Z]*connected", state, re.I):
                return "connected"
            if re.search(r"needs authentication|not logged in|authentication required|token expired", state, re.I):
                return "login-required"
            sys.exit("Claude Code could not verify MCP connectivity. Check /mcp and the network.")
    sys.exit("Conflicting or disabled Alligator Pricing MCP connection. No changes made.")


def connect(client, current, install, command):
    if current == "absent":
        if not install:
            sys.exit("Missing MCP connection.")
        print(f"{client}: adding Alligator Pricing MCP. Sign in and approve access in the browser when it opens.",
              flush=True)
        if client == "codex":
            args = ["add", SERVER, "--url", URL, "--oauth-client-id", "alligator-mcp-codex"]
        else:
            config = json.loads((PLUGIN / ".mcp.json").read_text())["mcpServers"][SERVER]
            expected = {"clientId": "alligator-mcp-claude", "callbackPort": 19823, "scopes": "crm:access"}
            if config != {"type": "http", "url": URL, "oauth": expected}:
                sys.exit("Unexpected Claude MCP configuration.")
            args = ["add-json", "--scope", "user", SERVER, json.dumps(config)]
        # Codex add may open the browser itself. Keep the native terminal attached.
        if subprocess.run(command("mcp", *args)).returncode:
            sys.exit("Setup interrupted. Check the CLI and browser before retrying. No automatic retry.")
        if client == "claude":
            # A new Claude entry needs login even before its first health probe succeeds.
            current = "login-required"
        else:
            current = status(client, command)
            if current == "absent":
                sys.exit("MCP registration failed.")
    for attempt in range(2):
        if client == "codex":
            # Share the exact client and startup options across lookup, login and verification.
            checker = runpy.run_path(str(PACKAGE / "bin/check-alligator-ai.py"))
            try:
                checker["main"](command)
                return 0
            except SystemExit as error:
                if error.code != 4:
                    raise
        elif current == "connected":
            print("Claude Code reports Connected. Account and catalog pending.")
            return 3
        if not install:
            sys.exit(f"Sign-in required. Run {installer_command(client)} to reconnect.")
        if attempt:
            sys.exit("Sign-in incomplete. Check the access grant in /mcp. No further login will be attempted.")
        print(f"{client}: opening Alligator Pricing MCP authorization. Approve access in your browser to continue.", flush=True)
        scopes = ["--scopes", "crm:access"] if client == "codex" else []
        login = subprocess.run(command("mcp", "login", SERVER, *scopes))
        if login.returncode:
            if client == "claude":
                sys.exit("Claude Code sign-in incomplete. If CLI login is unavailable, open /mcp and authenticate the Alligator Pricing MCP connection.")
            sys.exit("Codex sign-in incomplete. No further login will be attempted.")
        current = status(client, command)


@contextmanager
def isolated_directory():
    # Windows cannot remove a temporary directory while it is the current directory.
    previous = Path.cwd()
    with tempfile.TemporaryDirectory() as clean:
        try:
            os.chdir(clean)
            yield
        finally:
            os.chdir(previous)


def remove_connection(client, current, command):
    if current == "absent":
        print(f"{client}: connection already absent.")
        return
    flags = ["--scope", "user"] if client == "claude" else []
    result = subprocess.run(command("mcp", "remove", *flags, SERVER), capture_output=True, timeout=45)
    if result.returncode or status(client, command, removing=True) != "absent":
        sys.exit("Unable to verify removal. Check the connection in your client.")
    print(f"{client}: removed the local connection. Revoke access separately in Alligator if needed.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["install", "check", "uninstall"])
    parser.add_argument("--client", choices=["codex", "claude", "both"], required=True)
    parser.add_argument("--runtime", choices=["auto", "cli", "desktop", "cloud"], default="auto")
    parser.add_argument("--mcp-only", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.mcp_only and args.action == "uninstall":
        parser.error("--mcp-only is for installation and checks only")
    helpers["require_local_runtime"](args.runtime)
    code = 0
    with isolated_directory():
        for client in (["codex", "claude"] if args.client == "both" else [args.client]):
            try:
                step = "MCP configuration lookup"
                command = helpers["resolve_client"](client, args.runtime)
                removing = args.action == "uninstall"
                current = status(client, command, removing=removing)
                if removing:
                    remove_connection(client, current, command)
                    continue
                step = "MCP registration" if current == "absent" else "MCP client access"
                result = connect(client, current, args.action == "install", command)
                print(f"{client}: verify in the target conversation. Inspect the tool list and call only "
                      "get_current_account. If missing, open a fresh session once.")
                code = max(code, result)
            except OSError as exc:
                if args.action != "install" or not (isinstance(exc, PermissionError) or exc.errno == errno.EROFS):
                    raise
                print(f"{client}: local permission required for {step}. "
                      f"If allowed, request one-time approval in the host for "
                      f"{installer_command(client)}. "
                      "Continue only after approval. Stop if denied.", file=sys.stderr)
                return 77
    return code


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, KeyError, ValueError, subprocess.TimeoutExpired) as error:
        sys.exit("Check client availability, package and permissions: " + type(error).__name__)
