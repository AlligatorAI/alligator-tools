"""User-level installation. Only manage explicitly owned files."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

PACKAGE = Path(__file__).resolve().parents[1]
PLUGIN = PACKAGE / "plugins/alligator-ai"
SERVER = "alligator-crm"
URL = "https://alligatorcrm.com/mcp"
FILES = ("alligator-decorator/SKILL.md", "alligator-decorator/references/field-mapping.md",
         "alligator-supplier-sku/SKILL.md", "alligator-supplier-sku/pcna.py", "alligator-project-pricing/SKILL.md")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
    os.replace(f.name, path)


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
        for key, data in changes.items():
            save(root / key, data)
        save(state, json.dumps(dict(version=version, hashes={k: digest(v) for k, v in changes.items()})).encode())
        print(client, "skills installed", version)
    else:
        # A matching local manifest only proves that the installed copy hasn't changed.
        sku = "alligator-supplier-sku/SKILL.md"
        if old["hashes"][sku] != manifest["files"]["plugins/alligator-ai/skills/" + sku]:
            sys.exit("SKU instructions differ from this package. Check the latest distribution "
                     "and reopen the session after updating.")
        print(client, "skills verified", old["version"])


def status(client):
    args = [client, "mcp", "get", SERVER]
    if client == "codex":
        args.append("--json")
    result = subprocess.run(args, capture_output=True, text=True, timeout=45)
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
            return "connected" if "Connected" in fields.get("Status", "") else "configured"
    sys.exit("Conflicting or disabled alligator-crm configuration. No changes made.")


def connect(client, current, install):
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
        subprocess.run([client, "mcp", *args], check=True)
        current = status(client)
        if current == "absent":
            sys.exit("MCP registration failed.")
    for attempt in range(2):
        if client == "codex":
            code = subprocess.run([sys.executable, "-I", str(PACKAGE / "bin/check-alligator-ai.py")]).returncode
            if code != 4:
                return code
        elif current == "connected":
            print("Claude connected. Open a new session and follow README.md to verify tools and identity.")
            return 3
        if attempt or not install:
            sys.exit("Sign in via /mcp and retry the check.")
        print("Approve crm:access in your browser.", flush=True)
        scopes = ["--scopes", "crm:access"] if client == "codex" else []
        subprocess.run([client, "mcp", "login", SERVER, *scopes], check=True)
        current = status(client)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["install", "check", "uninstall"])
    parser.add_argument("--client", choices=["codex", "claude", "both"], required=True)
    args = parser.parse_args()
    code = 0
    with tempfile.TemporaryDirectory() as clean:
        os.chdir(clean)
        for client in (["codex", "claude"] if args.client == "both" else [args.client]):
            if args.action != "uninstall":
                current = status(client)
            prepare(client, args.action)
            if args.action != "uninstall":
                result = connect(client, current, args.action == "install")
                if result not in (0, 3):
                    return 1
                code = max(code, result)
    return code


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError:
        sys.exit("MCP setup incomplete. Complete authorization and retry installation.")
    except (OSError, KeyError, ValueError, subprocess.TimeoutExpired) as error:
        sys.exit("Check client availability, package and permissions: " + type(error).__name__)
