"""Build a reproducible MCP-only distribution from an explicit list."""
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
VERSION = "2.0.1"
FILES = [
    "README.md", "docs/Alligator-ChatGPT-Setup.md", "docs/Alligator-Claude-Cowork-Setup.md",
    "bin/alligator-ai.py", "bin/check-alligator-ai.py", "bin/alligator-client.py",
    "plugins/alligator-ai/.mcp.json", "plugins/alligator-ai/.claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
] + [f"bin/{action}-alligator-ai.{extension}" for action in ("install","check","uninstall")
     for extension in ("sh","ps1")]


def build():
    contents = {name: (ROOT/name).read_bytes() for name in FILES}
    data = dict(name="alligator-ai", displayName="Alligator Pricing MCP", version=VERSION,
                files={k: hashlib.sha256(v).hexdigest() for k,v in contents.items()})
    contents["manifest.json"] = (json.dumps(data, indent=2)+"\n").encode()
    (ROOT/"manifest.json").write_bytes(contents["manifest.json"])
    filename = f"alligator-ai-{VERSION}"
    archive = ROOT/"releases"/(filename+".zip")
    with ZipFile(archive, "w") as output:
        for name, content in contents.items():
            entry = ZipInfo(filename+"/"+name)
            entry.create_system = 3
            entry.external_attr = (0o100755 if name.endswith(".sh") else 0o100644) << 16
            output.writestr(entry, content, compress_type=ZIP_DEFLATED)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix(".zip.sha256").write_bytes(f"{digest}  {archive.name}\n".encode())


if __name__ == "__main__":
    build()
