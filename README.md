# Install Alligator Pricing MCP and Skills

## Copy installation prompt

Choose the app where you want to use Alligator. Copy only its message into a conversation there. Approve sign-in in the app when prompted.

[ChatGPT](#chatgpt) · [Claude Cowork](#claude-cowork) · [Codex and Claude Code](#codex-and-claude-code)

### ChatGPT

```text
Set up Alligator Pricing MCP in ChatGPT only. Stay in this chat. Do not inspect local files, run commands or request computer permissions.
First, check for the Alligator Pricing MCP connector. Verify its server URL is https://heyalligator.ai/mcp. If it uses the former address, ask the workspace owner to update it before reconnecting. If sign-in is needed, show the native Connect action if available. Otherwise give me one clickable next step at https://chatgpt.com/plugins to find Alligator Pricing MCP. If my workspace blocks it, tell me who can enable it. Pause until connected.
Once connected, inspect the available tools and call only get_current_account. Verify crm:access, the authorized account, and the public ACC_ and ORG_ references. Check whether alligator-decorator, alligator-supplier-sku and alligator-project-pricing are enabled in ChatGPT. Report unverified items as pending and give one next step. Show only “N tools available” for the tool count. Use the live Alligator catalog total and omit the count if unverified. Never request credentials or change account data.
```

### Claude Cowork

```text
Set up Alligator Pricing MCP in Claude Cowork only. Use Claude Connectors even if you can access files or a terminal. Do not run commands or download Skills before connecting.
First, check for the Alligator Pricing MCP connector and reuse it if present. Verify its server URL is https://heyalligator.ai/mcp. If it points to the former address, have the owner update the connection before reconnecting. If sign-in is needed, offer Connect if available. For a missing connector, link to https://claude.ai/customize/connectors and tell me to add https://heyalligator.ai/mcp, keep the detected Claude OAuth client (CIMD), and approve sign-in. If adding it requires an owner, tell me. If Claude requires Anthropic account verification before it can reply, mark tool verification as pending. Pause until connected.
Once connected, inspect the available tools and call only get_current_account. Verify crm:access, the authorized account, and the public ACC_ and ORG_ references. Check whether alligator-decorator, alligator-supplier-sku and alligator-project-pricing are enabled in Claude. Downloaded files alone do not count. Report unverified items as pending and give one next step. Show only “N tools available” for the tool count. Use the live Alligator catalog total and omit the count if unverified. Never request credentials or change account data.
```

If Alligator Pricing MCP is missing, see [first-time workspace setup](#chatgpt-and-claude-cowork-setup). A chat message cannot grant workspace access. If a new conversation is required after sign-in, paste the same message there.

### Codex and Claude Code

```text
Install, update, or reconnect Alligator Pricing MCP for Codex or Claude Code, whichever local client I’m using now.

Follow the latest installation instructions at
https://github.com/AlligatorAI/alligator-tools#local-codex-or-claude-code

Identify the active session first. In a cloud session, skip local installation and guide me through connecting Alligator Pricing MCP and enabling the three Skills in that workspace. For local setup, detect the operating system and active client. Install at user level for this client only. Download and verify the latest released package before running it.

On native Windows, use the PowerShell installer. If script execution is restricted, use the documented Python entry point without changing execution policy. On macOS, Linux, or WSL, use the Bash installer. Keep installation in the same environment as the active client. For a desktop session use --runtime desktop (PowerShell -Runtime desktop). For a terminal session use --runtime cli (PowerShell -Runtime cli).

Request one-time execution permission if needed. Do not request Full Access, administrator privileges, or disabled safeguards. Stop if permission is denied.

Complete installation, MCP configuration, OAuth sign-in, and verification in one continuous workflow. Check live authentication even if already installed. If signed out, authorization has expired, or crm:access is missing, initiate OAuth once and wait for me to finish sign-in. Continue verification afterward without asking me to request reconnection. Stop if I cancel.

Verify alligator-decorator, alligator-supplier-sku, alligator-project-pricing, and the required MCP tools. Call only get_current_account to verify the account and company. Do not rely on cached account information. Warn about legacy alligator-pricing or project overrides without changing them. Never fall back to local pricing.

Verify tool discovery and get_current_account through this conversation’s own MCP connection. A standalone check or Connected status alone leaves session verification pending. If needed, give me the verification prompt for one fresh session in this project. Do not repeat login just because a tool is missing.

Report the installed version, Skill status, connection status, product version, public ACC_ and ORG_ references, and any pending checks. Display the live tool count only as “N tools available”. Omit the count if unverified.

Never request passwords or tokens, and do not change business data.
```

## ChatGPT and Claude Cowork setup

See the [ChatGPT setup guide](https://github.com/AlligatorAI/alligator-tools/blob/main/docs/Alligator-ChatGPT-Setup.md) or the [Claude Cowork setup guide](https://github.com/AlligatorAI/alligator-tools/blob/main/docs/Alligator-Claude-Cowork-Setup.md).

Use an existing approved connector when available. A prompt can start setup and verification. Your platform controls installation, sign-in, workspace permissions and tool approvals.

| App | First-time setup for the workspace owner or authorized user | OAuth client |
| --- | --- | --- |
| [ChatGPT web](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt) | In workspace settings, add a custom MCP server with OAuth, scan its tools, test it and allow access for the intended users. | `alligator-mcp-chatgpt` |
| [Claude Cowork](https://claude.com/docs/connectors/custom/add-unlisted) | In Claude Connectors, add `https://heyalligator.ai/mcp`, keep the detected OAuth settings, then sign in and approve access. | **Claude’s OAuth client (CIMD)** |

Both connectors request `crm:access`. For ChatGPT, use **Alligator Pricing MCP**, URL `https://heyalligator.ai/mcp`, and the pre-registered public OAuth client in the table. Confirm the callback is `https://chatgpt.com/connector_platform_oauth_redirect`. For a new Claude connection, only paste the URL. Reuse an approved Claude connection once it points to the current server URL. If the settings require a client secret, contact the administrator.

### Share the three Skills

Review each download before installation. Use [ChatGPT Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) or [Claude Skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude) to upload or share each Skill where supported. Enable each Skill for the target workspace. A connector alone does not install Skills.

- [alligator-decorator 1.2.19](https://github.com/AlligatorAI/alligator-tools/raw/main/releases/alligator-decorator-1.2.19.zip) · [SHA-256](https://github.com/AlligatorAI/alligator-tools/raw/main/releases/alligator-decorator-1.2.19.zip.sha256)
- [alligator-project-pricing 1.2.19](https://github.com/AlligatorAI/alligator-tools/raw/main/releases/alligator-project-pricing-1.2.19.zip) · [SHA-256](https://github.com/AlligatorAI/alligator-tools/raw/main/releases/alligator-project-pricing-1.2.19.zip.sha256)
- [alligator-supplier-sku 1.2.19](https://github.com/AlligatorAI/alligator-tools/raw/main/releases/alligator-supplier-sku-1.2.19.zip) · [SHA-256](https://github.com/AlligatorAI/alligator-tools/raw/main/releases/alligator-supplier-sku-1.2.19.zip.sha256)

The full desktop installer is for local Codex and Claude Code projects only. Some workspaces restrict custom connectors, Skills, writes or file uploads. Verify file handling separately before relying on PDF imports.

## What you get

| Skill | What you can ask it to do |
| --- | --- |
| `alligator-decorator` | Import decorator price sheets and factory rules. |
| `alligator-supplier-sku` | Identify suppliers and capture supplier details and products from their websites. |
| `alligator-project-pricing` | In Alligator Pricing, build a project, add products and prepare a quote. The Skill can request missing supplier or decorator data and resume after verifying it. |

## What happens when you ask to import

Ask once, for example “Import this price sheet into Alligator Pricing” or “Import this SKU and add 100 blanks to Project A.” The agent checks the target and existing data, completes the requested steps, then reads back the result. If a decision is missing, it asks about that decision and continues after your answer. It reports optional gaps with the result.

Use “Preview only” to review a file or product without uploading or saving it. An estimate alone does not authorize changes. Carrier requests, draft replacement, deletion and formal quote confirmation still need separate approval. Your client's permission prompts still apply.

## Installation Instructions for AI Agents

Use the app named in the copied message. Never switch clients based on terminal access, project files or installed CLIs. If the message names no app and the target is unclear, ask once.

### ChatGPT or Claude Cowork

1. Stay in this chat even if a sandbox or terminal is available. Use the approved Alligator Pricing MCP connector. If disconnected, offer the platform’s sign-in action. If unavailable, link to [ChatGPT Plugins](https://chatgpt.com/plugins) or [Claude Connectors](https://claude.ai/customize/connectors) for the selected app and give the first-time setup step from the table above. Pause here until connected. Never substitute a shell command or ask for credentials.
2. Check which of the three Skills are actually enabled. If supported, offer to install missing shared Skills through the platform. Otherwise give the next relevant Skill link. Reading instructions from GitHub does not establish installation.
3. Inspect the connector’s tools. Call only its `get_current_account` and compare the account’s scope, product version and tool catalog against [required tools](#required-tools). Do not test writes. If the catalog is incomplete or unavailable, mark that check pending.
4. Report only verified results and one next step. Show only public account and company references. Never expose numeric IDs, raw responses or tokens. Resume after approval if supported. If a new chat is required, use the verification prompt below.

### Local Codex or Claude Code

Use Windows, macOS or Linux with Python 3.9+ and the selected CLI installed. On Windows, install Python for the current Windows user and make the selected CLI available on PATH. WSL uses the Linux workflow and Linux home directory; it does not install Skills for a Windows-native client.

1. **Check where you are running.** Use the specified local client. If you cannot run it here, direct the user to that client. The presence of both CLIs does not identify the active client. Ask which one only if the session is ambiguous. Use `--client both` only on explicit request.
2. **Check the local environment.** Check the terminal, target home, OS, Python and selected CLI. A local project with restricted writes can still run an approved installation. Do not stop based on a workspace boundary or a write probe. Only if the session truly cannot reach the target machine, ask the user to open a local project there in the selected client. For a missing prerequisite, give one next step.
3. **Verify the package.** Read `manifest.json` on [main](https://github.com/AlligatorAI/alligator-tools/tree/main) for the latest version. From the same commit, download `releases/alligator-ai-<version>.zip` and its `.zip.sha256` file to a temporary directory. Check SHA-256 before extracting. Verify the extracted version and each file against the repository manifest. Stop on any mismatch. The same-repository checksum checks integrity only.
4. **Request only the access needed for setup.** Run the matching command from the verified package directory. When the sandbox restricts user-level writes, use the host’s native approval flow for that exact command. Explain that it installs three user-level Skills, configures Alligator Pricing MCP and starts browser sign-in if needed.
   - **Codex** — Request one-time command approval when available. Do not request a permanent command rule.
   - **Claude Code** — Submit the installer through PowerShell on Windows or the Bash tool on macOS/Linux and use its normal permission prompt. If sandbox approval is offered, request it for this command only.
   - **After approval** — Let the approved command finish. If it already stopped with exit 77, retry the same verified command once with the approved access. Continue to OAuth and verification without asking the user to repeat the request. Never retry a cancelled sign-in automatically.
   - **If blocked** — Respect denial or managed policy. Never ask for Full Access, sudo, disabled safeguards or a different installation location. If the host lacks an approval action or the approved retry still fails, report the blocked step and offer the verified client-specific command for the user’s local terminal only if policy permits. Preserve links, unmanaged files and local edits.
5. **Connect in the same run.** Always use the installer, even for a current installation. It reuses unchanged files. Wait for the live check and any browser sign-in to finish. If the installer already started OAuth, do not start another login. On a network error, cancellation or policy denial, report the problem and stop. Never use an earlier account or tool count as evidence of a live connection.
6. **Verify without saving data.** Follow [the checks below](#verify-update-or-uninstall). Compare all managed Skill files with the package manifest. Verify discovery in a fresh local session, including any project overrides. If the session cannot be refreshed here, give the short verification prompt below and mark discovery pending.
7. **Keep the result short.** Report the package version, Skills verified out of three, MCP connection, OAuth scope, tool availability, the authorized account and public account/company references. Mark anything you could not verify as pending. Give one next step if needed. Never print credentials, raw account responses or numeric IDs.

### Reconnect after the domain change

Use v1.2.19 or later. If you installed v1.2.18, update the existing local connection to the current server URL and sign in again.

Verify that the configured server URL is `https://heyalligator.ai/mcp`. For a managed cloud connector, an administrator may need to update or recreate it. Sign in again after updating the server URL.

For a local installation, the installer registers `alligator-pricing` and prompts for authorization. If you previously installed `alligator-crm`, verify the new connection in `/mcp` before removing that old entry in your client settings. The installer leaves the previous connection in place.

### Installer commands

Local permission approval and account sign-in are separate steps. The host controls approval prompts. Run one command from the verified package directory. These commands are also available for manual installation.

```bash
bash bin/install-alligator-ai.sh --client codex
bash bin/install-alligator-ai.sh --client claude
bash bin/install-alligator-ai.sh --client both
```

On **Windows PowerShell**, run one command from the verified package directory.

```powershell
.\bin\install-alligator-ai.ps1 -Client codex
.\bin\install-alligator-ai.ps1 -Client claude
.\bin\install-alligator-ai.ps1 -Client both
```

If PowerShell blocks script execution, use Python directly from the same directory. Keep the execution policy unchanged.

```powershell
py -3 -I .\bin\alligator-ai.py install --client codex
```

Replace `codex` with `claude` for Claude Code. If the Python launcher is unavailable, use `python` for Python 3.9 or newer. Windows installation does not require Git Bash. The installer supports native CLI executables and standard npm installations. It preserves JSON arguments, spaces and Unicode in paths.

On Windows the default Skill directories are `%USERPROFILE%\.agents\skills` for Codex and `%USERPROFILE%\.claude\skills` for Claude Code. A configured `CLAUDE_CONFIG_DIR` is respected. Run the installer in the same Windows or WSL environment as the client.

Codex uses `~/.agents/skills/`. Claude Code uses `~/.claude/skills/` or its configured Skills directory. Alligator Pricing MCP registers as `alligator-pricing` in local clients. The installer reuses a matching connection under that name. Sign in through the browser and approve `crm:access` for the authorized account. If Claude Code needs interactive sign-in, open `/mcp`, select `alligator-pricing` and authenticate. If authorization was interrupted, retry for that client.

## Verify, update or uninstall

Run the check for your client. On Windows use `.\bin\check-alligator-ai.ps1 -Client codex`. For an explicit uninstall request use `.\bin\uninstall-alligator-ai.ps1 -Client codex`. The equivalent Python commands are `py -3 -I .\bin\alligator-ai.py check --client codex` and `py -3 -I .\bin\alligator-ai.py uninstall --client codex`. Use `claude` for Claude Code. Both platforms leave shared MCP configuration and OAuth grants intact when uninstalling Skills.

```bash
bash bin/check-alligator-ai.sh --client codex
```

Only for an explicit uninstall request, run `bash bin/uninstall-alligator-ai.sh --client codex`.

Replace codex with claude or both as needed. Install from a newer archive to update. Unmanaged files, links and modified files are protected. Move conflicting copies aside after reviewing them. Uninstall leaves the shared MCP and OAuth grant intact. To disconnect permanently, remove the server in your client and revoke the grant in CRM.

Check with the latest package. The check compares the managed SKU instructions with this package and flags a Codex catalog that still offers the retired lookup_supplier_product tool. In the target project, start a fresh session and verify that the active SKU skill uses lookup_supplier_sku for capture and refresh. A project-local copy or an open session can still have different instructions.

The standalone check never launches a login. To reconnect, run the installer for the affected client. Codex checks the live catalog and calls only `get_current_account`. When sign-in is required, the installer runs `codex mcp login alligator-pricing --scopes crm:access` once, then verifies the account again. Claude Code uses its MCP connection status and may require interactive authentication through `/mcp`. Exit 0 on a Codex install or check verifies the separate process only. Exit 3 indicates that Claude Code reports Connected but still needs the session check below. In both cases, keep setup pending until the target conversation discovers the required catalog and calls get_current_account successfully. Other nonzero exits mean setup is incomplete. If a client failed, retry it separately.

Run from the target project using the path to the extracted script to detect project copies. The installer only warns about legacy or overlapping Skills. Review any custom edits before updating. Never remove a link or replace a customized Skill automatically. If a custom Skill blocks the update, run the same installer or check with `--mcp-only` (PowerShell `-McpOnly`) to finish the connection separately. Keep Skill verification pending. This option skips all Skill writes and checks.

Use `--runtime desktop` for a local desktop session or `--runtime cli` for a terminal (PowerShell uses `-Runtime`). On macOS the desktop Codex option requires a detectable bundled ancestor. It reuses that executable and its explicit OAuth storage flag for registration, login and checks. If detection fails, use the desktop MCP settings. Auto mode falls back to PATH. On other platforms and for Claude Code, the local CLI check is preliminary. Cloud sessions should follow their workspace connector setup. Use `--runtime cloud` to stop local setup when automatic detection is inconclusive.

If a fresh session is needed, paste this into the same local project.

```text
Use this conversation’s own MCP connection. If discovery fails, report session verification pending and stop without signing in again or using local pricing. Verify that alligator-decorator, alligator-supplier-sku and alligator-project-pricing are active in this project. Check my MCP tools against https://github.com/AlligatorAI/alligator-tools#required-tools
Call only get_current_account. Report the account’s product name, crm:access, public ACC_ and ORG_ references, and any missing or unverified items. Show only “N tools available” for the tool count. Use the live Alligator catalog total and omit the count if unverified. Do not change account data.
```

## Required tools

Ignore client prefixes when comparing names. All supported accounts require the following tools.

complete_decoration_source_upload, confirm_supplier_sku, create_company_factory, find_deals, find_decoration_methods, find_factories, find_supplier_profiles, get_current_account, get_deal, get_deal_product, get_decoration_method, get_decoration_source_page, get_factory, get_factory_common_rules, get_factory_terms, get_quote_version, get_supplier_profile, get_supplier_sku, list_quote_versions, lookup_supplier_sku, normalize_supplier_sku, preflight_decoration_method, prepare_decoration_source_upload, save_factory_common_rule, save_factory_terms, save_supplier_common_rule, save_supplier_profile, search_supplier_skus, submit_supplier_identity, suggest_deal_customers, sync_decoration_method, sync_factory_common_data

Accounts with automatic pricing access also require these project-pricing tools.

add_project_product, confirm_project_quote, create_pricing_project, delete_project_product, duplicate_project_product, estimate_project_shipping, get_product_pricing_options, get_project_context, get_project_pricing, preview_product_pricing, save_product_pricing, save_project_pricing_defaults, save_project_shipping, set_project_product_inclusion, update_pricing_project, update_project_product

Use the capabilities returned by `get_current_account` to select the tool list, and use its product name in the verification summary. Report any pricing tools exposed to an account without automatic pricing access.

## Alternative Claude Code marketplace installation

Use this option instead of the installer if you prefer plugin management. Keep the extracted directory. Avoid duplicate Alligator plugins or MCP connections.

```bash
claude plugin marketplace add "$PWD"
claude plugin install alligator-ai@alligator-ai-marketplace --scope user
```

Open /mcp, authorize the bundled connection, then run the session check above. Manage plugin updates and removal through Claude Code.
