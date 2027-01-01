# Alligator Pricing MCP · V2

Connect your Alligator account to work with supplier products, decorator price sheets and project quotes. The server supplies instructions as you work. **No local Skills are required.**

| Your app | Start here |
| --- | --- |
| Codex or Claude Code on your computer | [Copy the setup request](#local-setup) or [run the installer](#terminal-install) |
| ChatGPT | [Connect in your workspace](docs/Alligator-ChatGPT-Setup.md) |
| Claude Cowork | [Add a web connector](docs/Alligator-Claude-Cowork-Setup.md) |

Use `https://heyalligator.ai/mcp` with OAuth and the `crm:access` permission. Sign in to the intended company. Review the access request in your browser. Never send passwords, codes, OAuth links or tokens in chat.

If upgrading from V1, disable the old Alligator Skills in your client. The V2 installer leaves existing local files intact.

## Local setup

Paste this into **Codex or Claude Code** on the computer where you use Alligator.

```text
Set up Alligator Pricing MCP V2 for this local client only. Use the V2 installer from
https://github.com/AlligatorAI/alligator-tools and follow its Terminal install section.
Check that manifest.json has major version 2 before running anything. If it does not, stop.
Use the local client on this machine and run the installer with an interactive terminal.
Use my current user account. Install only the MCP connection. Do not install Skills,
plugins or unrelated software. Keep other connections intact.
Start browser authorization immediately as part of setup. Do not wait for me to
ask for the login page. Let me sign in and approve access myself. Continue after
approval. If I cancel, stop. Never paste authentication URLs or credentials into chat.
Inspect the available tools and call only get_current_account. Verify crm:access,
the account’s productName (if available), the public account and company references, and the V2 tools in the
Verification section. Report any checks still pending. Do not change Alligator data.
```

Claude Code may return exit code 3 after connecting. Continue with the in-chat check below.

The installer asks the client to open your default browser when sign-in is needed. If the client already signed you in during registration, it reuses that grant. Keep the terminal open until the browser returns control. If a browser is blocked, open the link **in the local CLI's own prompt** on the same computer. A managed device may require approval to launch the browser.

In ChatGPT or Claude Cowork, use the linked web guide instead. The app controls sign-in. Select **Connect** if it appears. No terminal command is needed.

## Terminal install

Use a current Codex or Claude Code CLI and Python 3.9 or newer. [Download the MCP-only package](releases/alligator-ai-2.0.1.zip) and [checksum](releases/alligator-ai-2.0.1.zip.sha256). Extract the package and open a terminal in the folder containing `bin`. You can also run these commands from a checkout of this repository. Choose one client.

**macOS or Linux**

```bash
bash bin/install-alligator-ai.sh --client codex
```

```bash
bash bin/install-alligator-ai.sh --client claude
```

**Windows PowerShell**

```powershell
.\bin\install-alligator-ai.ps1 -Client codex
```

```powershell
.\bin\install-alligator-ai.ps1 -Client claude
```

If PowerShell scripts are restricted, use `py -3 -I .\bin\alligator-ai.py install --client codex` or replace `codex` with `claude`. The installer registers `alligator-pricing` for the current user. Claude Code uses local callback port 19823. The client manages OAuth credentials. If the connection name already points elsewhere, setup stops without replacing it.

## Verification

In the connected app, send this request.

> Check Alligator Pricing MCP. Inspect the available tools and call only get_current_account. Before lookup, say “current account”. Use the returned productName when present, otherwise say “current account”. Show public ACC_ and ORG_ references, and whether crm:access is granted. Check for capture_supplier_sku, import_decorator_pricing, get_workflow_status and get_workflow_reference. For Alligator Pricing accounts with full access, also check price_project. Do not start a workflow or change records.

If the tools are missing from the current conversation, open a new one with Alligator enabled. Confirm that the account and company match. A successful login alone does not verify the tool list.

For a local check without opening a sign-in page, run `bash bin/check-alligator-ai.sh --client codex` or `.\bin\check-alligator-ai.ps1 -Client codex`. Substitute `claude` for Claude Code. Codex checks the catalog and account through its local app server. Claude Code reports connection status only. Exit code 3 means connected with in-chat verification still pending. If sign-in expired, run the installer again.

## Disconnect

To remove only this user-level connection, run `bash bin/uninstall-alligator-ai.sh --client codex` or `.\bin\uninstall-alligator-ai.ps1 -Client codex`. Substitute `claude` for Claude Code. To revoke the account grant as well, open **MCP authorizations** in Alligator and revoke the matching connection.

Previous packages under `releases/` are historical archives. Use the V2 package linked above for a new connection.
