"""Exercise the public launchers with isolated fake clients. No network or user configuration."""
import hashlib
import zipfile
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import runpy

ROOT = Path(__file__).resolve().parents[1]
FAKE = r'''
import json, os, sys
from pathlib import Path
client = Path(sys.argv[0]).name
root = Path.home()
cfg = root / (client + ".configured")
signed = root / (client + ".signed")
scenario = os.getenv("CASE")
url = "https://heyalligator.ai/mcp"
server = "alligator-pricing"
def record(value):
    with (root / "events").open("a") as f:
        print(value, file=f)
args = sys.argv[1:]
if args == ["app-server"]:
    assert client == "codex"
    for line in sys.stdin:
        req = json.loads(line)
        method = req["method"]
        if method == "initialized":
            continue
        if method == "initialize":
            result = {}
        elif method == "thread/start":
            assert req["params"]["ephemeral"]
            result = {"thread":{"id":"test"}}
        elif method == "mcpServerStatus/list":
            record("list")
            tools = "get_current_account capture_supplier_sku import_decorator_pricing get_workflow_status get_workflow_reference submit_workflow_evidence answer_workflow_questions cancel_workflow reconcile_workflow".split()
            if scenario != "crm":
                tools += "price_project save_product_pricing estimate_project_shipping confirm_project_quote".split()
            if scenario == "old":
                tools.append("lookup_supplier_sku")
            if scenario == "missing":
                tools.remove("price_project")
            result = {"data":[{"name":server,"tools":dict.fromkeys(tools,{}),
                       "authStatus":"oAuth" if signed.exists() else "notLoggedIn"}]}
        else:
            assert method == "mcpServer/tool/call" and req["params"]["tool"] == "get_current_account"
            record("account")
            result = {"structuredContent":{"productCode":"WORKSPACE" if scenario=="crm" else "PRICING",
                      "productName":"Example Workspace" if scenario=="crm" else None,
                      "scopes":["crm:access"],"accountId":"ACC_"+"A"*16,"companyId":"ORG_"+"B"*16}}
        print(json.dumps({"id":req["id"],"result":result}),flush=True)
    sys.exit()
assert args[0] == "mcp"
record(args[1])
if args[1] == "get":
    if not cfg.exists():
        sys.exit("No MCP server found with name: "+server)
    if scenario == "conflict":
        url = "https://example.invalid/mcp"
    if client == "codex":
        print(json.dumps({"transport":{"url":url}}))
    else:
        print("Scope: User config\nURL: "+url+"\nStatus: "+("Connected" if signed.exists() else "Needs authentication"))
elif args[1] == "add-json":
    assert args[2:5] == ["--scope","user",server]
    entry = json.loads(args[5])
    assert entry == {"url":url,"type":"http","oauth":{"clientId":"alligator-mcp-claude","callbackPort":19823,"scopes":"crm:access"}}
    cfg.touch()
elif args[1] == "add":
    assert args[2:] == [server,"--url",url,"--oauth-client-id","alligator-mcp-codex"]
    cfg.touch()
    if scenario == "auto":
        signed.touch()
elif args[1] == "login":
    assert args[2:] == [server]+(["--scopes","crm:access"] if client=="codex" else [])
    if scenario == "cancel":
        sys.exit(1)
    signed.touch()
elif args[1] == "remove":
    assert args[2:] == (["--scope","user"] if client=="claude" else [])+[server]
    cfg.unlink()
else:
    sys.exit(1)
'''


class Setup(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.home = Path(self.folder.name)
        self.existing_skills = set()
        for name in ("codex", "claude"):
            path = self.home / name
            path.write_text("#!" + sys.executable + "\n" + FAKE)
            path.chmod(0o700)

    def execute(self, client="codex", action="install", scenario="", expected=0):
        log = self.home / "events"
        log.write_text("")
        env = dict(PATH=str(self.home)+os.pathsep+os.path.dirname(sys.executable)+":/usr/bin:/bin",
                   HOME=str(self.home), CASE=scenario)
        result = subprocess.run(["bash", str(ROOT / "bin" / (action+"-alligator-ai.sh")), "--client", client, "--runtime", "cli"],
                                cwd=self.home, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=12)
        self.assertEqual(result.returncode, expected, result.stdout+result.stderr)
        self.assertEqual(set(self.home.rglob("SKILL.md")), self.existing_skills)
        if not self.existing_skills:
            self.assertFalse(list(self.home.rglob("skills")))
        if client == "codex" and expected == 0 and action != "uninstall":
            self.assertIn("Example Workspace." if scenario == "crm" else "Current account.", result.stdout)
        return log.read_text().splitlines()

    def test_first_sign_in_then_reuse(self):
        for client, expected in (("codex",0),("claude",3)):
            first = self.execute(client,expected=expected)
            self.assertEqual(first.count("login"),1)
            self.assertNotIn("login",self.execute(client,expected=expected))
            self.assertIn("remove",self.execute(client,"uninstall"))

    def test_codex_registration_already_authorized(self):
        self.assertEqual(self.execute(scenario="auto"),["get","add","get","list","account"])

    def test_existing_expired_grant(self):
        for client, expected in (("codex",0),("claude",3)):
            (self.home / (client+".configured")).touch()
            self.assertNotIn("login",self.execute(client,"check",expected=1))
            self.assertEqual(self.execute(client,expected=expected).count("login"),1)

    def test_cancel_stops(self):
        for client in ("codex","claude"):
            self.assertEqual(self.execute(client,scenario="cancel",expected=1).count("login"),1)

    def test_conflict_preserved(self):
        for client in ("codex","claude"):
            (self.home / (client+".configured")).touch()
            for action in ("install","uninstall"):
                self.assertEqual(self.execute(client,action,"conflict",1),["get"])

    def test_product_and_catalog(self):
        self.assertIn("account",self.execute(scenario="crm"))
        for scenario in ("old","missing"):
            self.assertNotIn("login",self.execute(scenario=scenario,expected=1))

    def test_desktop_uses_same_login_and_verification_client(self):
        resolve = runpy.run_path(str(ROOT/"bin/alligator-client.py"))["resolve_client"]
        prefix = ["/synthetic/Codex.app/Contents/Resources/codex","-c","features.secret_auth_storage=true"]
        with patch.dict(resolve.__globals__, {"desktop_codex": lambda: prefix}):
            command = resolve("codex", "auto")
            self.assertEqual(command("mcp","login"), prefix+["mcp","login"])
            self.assertEqual(command("app-server"), prefix+["app-server"])

    def test_cloud_never_changes_local_config(self):
        for client in ("codex","claude"):
            result = subprocess.run([sys.executable, "-I", str(ROOT/"bin/alligator-ai.py"), "install",
                                     "--client", client, "--runtime", "cloud"], cwd=self.home,
                                    env={"HOME":str(self.home),"PATH":str(self.home)},capture_output=True)
            self.assertEqual(result.returncode,1)
            self.assertIn(b"Cloud session detected",result.stderr)
            self.assertFalse((self.home/"events").exists())

    def test_upgrade_preserves_custom_skills(self):
        for base in (".agents", ".codex", ".claude"):
            path = self.home / base / "skills/alligator-decorator/SKILL.md"
            path.parent.mkdir(parents=True)
            path.write_text("custom")
            self.existing_skills.add(path)
        for client, expected in (("codex", 0), ("claude", 3)):
            self.execute(client, expected=expected)
            self.execute(client, "uninstall")
            for path in self.existing_skills:
                self.assertEqual(path.read_text(), "custom")

    def test_v2_archive_and_public_copy(self):
        manifest = json.loads((ROOT / "manifest.json").read_bytes())
        version = manifest["version"]
        self.assertTrue(version.startswith("2."))
        name = "alligator-ai-" + version
        archive = ROOT / "releases" / (name + ".zip")
        self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(),
                         archive.with_suffix(".zip.sha256").read_text().split()[0])
        with zipfile.ZipFile(archive) as package:
            self.assertCountEqual(package.namelist(), [name + "/" + f for f in [*manifest["files"], "manifest.json"]])
            self.assertEqual(package.read(name + "/manifest.json"), (ROOT / "manifest.json").read_bytes())
            for f, digest in manifest["files"].items():
                payload = package.read(name + "/" + f)
                self.assertEqual(payload, (ROOT / f).read_bytes(), f)
                self.assertEqual(hashlib.sha256(payload).hexdigest(), digest, f)
                if f.endswith((".md", ".json")):
                    self.assertNotRegex(payload.decode(), r"(?i)\blite\b|alligator-ai-1\.")

    def test_no_local_skills(self):
        self.assertFalse(list((ROOT/"plugins").rglob("SKILL.md")))
        self.assertFalse(any("skills/" in name for name in json.loads((ROOT/"manifest.json").read_text())["files"]))


if __name__ == "__main__":
    unittest.main()
