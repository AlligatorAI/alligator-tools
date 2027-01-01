"""User-level installation. Only manage explicitly owned files."""
from contextlib import contextmanager
import argparse
import errno
import hashlib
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
FILES = ("alligator-decorator/SKILL.md", "alligator-decorator/references/field-mapping.md",
         "alligator-supplier-sku/SKILL.md", "alligator-supplier-sku/pcna.py", "alligator-project-pricing/SKILL.md")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save_all(changes):
    # Stage every write first. A blocked directory must not leave untracked Skill files.
    pending = {}
    previous = {}
    applied = []
    try:
        for path, data in changes.items():
            previous[path] = path.read_bytes() if path.exists() else None
            if previous[path] == data:
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
                pending[path] = Path(f.name)
                f.write(data)
        for path, temp in pending.items():
            os.replace(temp, path)
            applied.append(path)
    except OSError:
        for path in reversed(applied):
            if path.is_symlink() or path.read_bytes() != changes[path]:
                sys.exit("Installation interrupted. Review changed files before retrying.")
            if previous[path] is None:
                path.unlink()
            else:
                with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
                    pending[path] = Path(f.name)
                    f.write(previous[path])
                os.replace(f.name, path)
        raise
    finally:
        for temp in pending.values():
            temp.unlink(missing_ok=True)


def check_local_access(result):
    # Never echo CLI diagnostics, which may include private configuration.
    if result.returncode and re.search(
            r"\b(?:EACCES|EPERM|EROFS)\b|operation not permitted|read-only file system|"
            r"access is denied|\[WinError 5\]|permission denied(?:\s*$|: /| /| \(os error 13\))",
            result.stderr + result.stdout, re.I):
        raise PermissionError()


def prepare(client, action):
    root = (Path.home() / ".agents/skills" if client == "codex" else
            Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / "skills")
    state = root / ".alligator-ai.json"
    if state.is_symlink():
        sys.exit("Unexpected state link.")
    old = json.loads(state.read_text()) if state.exists() else {}
    if action == "uninstall" and not old:
        print(client, "has no managed installation.")
        return
    if action == "check" and not old:
        sys.exit(client + " has no managed installation.")
    manifest = json.loads((PACKAGE / "manifest.json").read_text())
    version = manifest["version"]
    if old and action == "install" and tuple(map(int, old["version"].split("."))) > tuple(map(int, version.split("."))):
        sys.exit("A newer version is installed.")
    changes = {}
    for key in FILES:
        path = root / key
        if any(p.is_symlink() for p in (path, path.parent, root / key.split("/")[0])):
            sys.exit("Refusing to change a linked skill: " + key)
        expected = old.get("hashes", {}).get(key)
        if path.exists():
            if not expected or not path.is_file() or digest(path.read_bytes()) != expected:
                sys.exit("Unmanaged or modified file preserved: " + str(path))
        elif action == "check":
            sys.exit("Missing file: " + key)
        if action == "install":
            data = (PLUGIN / "skills" / key).read_bytes()
            if digest(data) != manifest["files"]["plugins/alligator-ai/skills/" + key]:
                sys.exit("Damaged package: " + key)
            changes[key] = data
    if action == "uninstall":
        for key in FILES:
            if key in old["hashes"]:
                (root / key).unlink(missing_ok=True)
        state.unlink()
        for directory in ("alligator-decorator/references", "alligator-decorator", "alligator-supplier-sku",
                          "alligator-project-pricing"):
            try:
                (root / directory).rmdir()
            except OSError:
                pass
        print(client, "skills removed. Shared MCP configuration and authorization preserved.")
    elif action == "install":
        updates = {root / key: data for key, data in changes.items()}
        updates[state] = json.dumps(dict(version=version, hashes={k: digest(v) for k, v in changes.items()})).encode()
        save_all(updates)
        print(client, "skills installed", version)
    else:
        # A matching local manifest only proves that the installed copy hasn't changed.
        sku = "alligator-supplier-sku/SKILL.md"
        if old["hashes"][sku] != manifest["files"]["plugins/alligator-ai/skills/" + sku]:
            sys.exit("SKU instructions differ from this package. Check the latest distribution "
                     "and reopen the session after updating.")
        for key in FILES:
            if old["hashes"][key] != manifest["files"]["plugins/alligator-ai/skills/" + key]:
                sys.exit("Managed Skill differs from this package: " + key)
        print(client, "skills verified", old["version"])


def status(client, command):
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
        if fields.get("URL") == URL and fields.get("Scope", "").lower().startswith("user"):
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
        if client == "codex":
            args = ["add", SERVER, "--url", URL, "--oauth-client-id", "alligator-mcp-codex"]
        else:
            config = json.loads((PLUGIN / ".mcp.json").read_text())["mcpServers"][SERVER]
            if config["url"] != URL:
                sys.exit("Unexpected MCP URL.")
            args = ["add-json", "--scope", "user", SERVER, json.dumps(config)]
        registration = subprocess.run(command("mcp", *args), capture_output=True, text=True, encoding="utf-8", errors="replace")
        check_local_access(registration)
        if registration.returncode:
            sys.exit("MCP registration failed. Check the client configuration before signing in.")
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


def warn_conflicts(client, project):
    home = Path.home()
    if client == "codex":
        roots = [home / ".agents/skills", Path(os.getenv("CODEX_HOME") or home / ".codex") / "skills"]
        names = (".agents", ".codex")
    else:
        roots = [Path(os.getenv("CLAUDE_CONFIG_DIR") or home / ".claude") / "skills"]
        names = (".claude",)
    for parent in (project, *project.parents):
        if parent == home:
            break
        for name in names:
            folder = parent / name / "skills"
            roots.append(folder)
            for skill in {Path(f).parts[0] for f in FILES}:
                if (folder / skill / "SKILL.md").is_file():
                    print(f"{client}: project copy of {skill} detected. Verify the active version.")
        if (parent / ".git").exists():
            break
    if any((root / "alligator-pricing" / "SKILL.md").is_file() for root in roots):
        print(f"{client}: legacy alligator-pricing detected. Use alligator-project-pricing. "
              "Do not fall back to local pricing. Existing files unchanged.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["install", "check", "uninstall"])
    parser.add_argument("--client", choices=["codex", "claude", "both"], required=True)
    parser.add_argument("--runtime", choices=["auto", "cli", "desktop", "cloud"], default="auto")
    parser.add_argument("--mcp-only", action="store_true", help="Leave customized Skills untouched and unverified.")
    args = parser.parse_args()
    if args.mcp_only and args.action == "uninstall":
        parser.error("--mcp-only is for installation and checks only")
    helpers["require_local_runtime"](args.runtime)
    project = Path.cwd()
    code = 0
    with isolated_directory():
        for client in (["codex", "claude"] if args.client == "both" else [args.client]):
            try:
                step = "MCP configuration lookup"
                if args.action != "uninstall":
                    warn_conflicts(client, project)
                    command = helpers["resolve_client"](client, args.runtime)
                    current = status(client, command)
                step = "user-level Skill files"
                if args.mcp_only:
                    print(f"{client}: MCP only. Skills unchanged and unverified.")
                else:
                    prepare(client, args.action)
                if args.action != "uninstall":
                    step = "MCP registration" if current == "absent" else "MCP client access"
                    result = connect(client, current, args.action == "install", command)
                    if result not in (0, 3):
                        return 1
                    print(f"{client}: session verification pending. In the target project, discover "
                          "alligator-pricing and call only get_current_account using the conversation's own MCP. "
                          "If unavailable, open a fresh session once. Missing MCP access alone does not prove expired OAuth.")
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
