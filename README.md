# Install Alligator AI Assistant

## Copy installation prompt

Paste this once in **ChatGPT or Claude Cowork**. Use a workspace that allows Alligator CRM. Sign in and approve access when prompted. Your administrator may need to enable the connector and share the Skills first.

```text
Set up Alligator AI Assistant in the app I’m using now.
In ChatGPT or Claude Cowork, use the Alligator CRM connector (https://alligatorcrm.com/mcp). Never run a local installer in these chats. If needed, prompt me to connect or sign in. If the connector is unavailable, give me one next step for this app.
Check alligator-decorator, alligator-supplier-sku and alligator-project-pricing. Inspect the available tools and call only get_current_account. Verify crm:access, CRM or Lite, and the public ACC_ and ORG_ references. Do not change CRM data. Continue after approvals. Tell me briefly what works and what’s still pending. Never ask for tokens or passwords.
```

### Codex and Claude Code

```text
Please install or update the Alligator CRM AI Assistant (https://github.com/AlligatorAI/alligator-tools#local-codex-or-claude-code) to the latest released version at the user level for this local client only (Codex or Claude Code). Configure the MCP connection and guide me through OAuth authorization if needed. Verify all three Skills (alligator-decorator, alligator-supplier-sku, and alligator-project-pricing), the required MCP tools, and the crm:access permission. Call only get_current_account to verify the connected account and company. Report the public account and company references and any checks still pending. Do not change CRM data.
```

## ChatGPT and Claude Cowork setup

Use an existing approved connector when available. A prompt can start setup and verification. Your platform controls installation, sign-in, workspace permissions and tool approvals.

| App | First-time setup for the workspace owner or authorized user | Predefined OAuth client ID |
| --- | --- | --- |
| [ChatGPT web](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt) | In workspace settings, add a custom MCP server with OAuth, scan its tools, test it and allow access for the intended users. | `alligator-mcp-chatgpt` |
| [Claude Cowork](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp) | In Claude Connectors, add a custom connector. Choose OAuth and **Your own OAuth client**, then connect your account. | `alligator-mcp-cowork` |

Use **Alligator CRM**, URL `https://alligatorcrm.com/mcp`, scope `crm:access`, public client with PKCE and no client secret. Use these settings only after the server supports the client. ChatGPT must show `https://chatgpt.com/connector_platform_oauth_redirect` and Claude must use `https://claude.ai/api/mcp/auth_callback`. If the callback differs or the app requires a secret, stop and contact the administrator.

### Share the three Skills

Review each download before installation. Use [ChatGPT Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) or [Claude Skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude) to upload or share each Skill where supported. Enable each Skill for the target workspace. A connector alone does not install Skills.

- [alligator-decorator 1.2.11](https://github.com/AlligatorAI/alligator-tools/raw/main/releases/alligator-decorator-1.2.11.zip) · [SHA-256](https://github.com/AlligatorAI/alligator-tools/raw/main/releases/alligator-decorator-1.2.11.zip.sha256)
- [alligator-project-pricing 1.2.11](https://github.com/AlligatorAI/alligator-tools/raw/main/releases/alligator-project-pricing-1.2.11.zip) · [SHA-256](https://github.com/AlligatorAI/alligator-tools/raw/main/releases/alligator-project-pricing-1.2.11.zip.sha256)
- [alligator-supplier-sku 1.2.12](https://github.com/AlligatorAI/alligator-tools/raw/main/releases/alligator-supplier-sku-1.2.12.zip) · [SHA-256](https://github.com/AlligatorAI/alligator-tools/raw/main/releases/alligator-supplier-sku-1.2.12.zip.sha256)

The full desktop installer is for local Codex and Claude Code projects only. Some workspaces restrict custom connectors, Skills, writes or file uploads. Verify file handling separately before relying on PDF imports.

## What you get

| Skill | What you can ask it to do |
| --- | --- |
| `alligator-decorator` | Import decorator price sheets and factory rules. |
| `alligator-supplier-sku` | Identify suppliers and capture supplier details and products from their websites. |
| `alligator-project-pricing` | In Lite, build a project, add products and prepare a quote. The Skill can request missing supplier or decorator data and resume after verifying it. |

## What happens when you ask to import

Ask once, for example “Import this price sheet into CRM” or “Import this SKU and add 100 blanks to Project A.” The agent checks the target and existing data, completes the requested steps, then reads back the result. If a decision is missing, it asks about that decision and continues after your answer. It reports optional gaps with the result.

Use “Preview only” to review a file or product without uploading or saving it. An estimate alone does not authorize changes. Carrier requests, draft replacement, deletion and formal quote confirmation still need separate approval. Your client's permission prompts still apply.

## Installation Instructions for AI Agents

Identify the active app before checking for a terminal. Ask only if the app is ambiguous.

### ChatGPT or Claude Cowork

1. Stay in this chat even if a sandbox or terminal is available. Use the approved Alligator CRM connector. If disconnected, offer the platform’s sign-in action. If unavailable, point to the matching setup step above and mark setup pending. Never substitute a shell command or ask for credentials.
2. Check which of the three Skills are actually enabled. If supported, offer to install missing shared Skills through the platform. Otherwise give the next relevant Skill link. Reading instructions from GitHub does not establish installation.
3. Inspect the connector’s tools. Call only its `get_current_account` and compare the account’s scope, product version and tool catalog against [required tools](#required-tools). Do not test writes. If the catalog is incomplete or unavailable, mark that check pending.
4. Report only verified results and one next step. Show only public account and company references. Never expose numeric IDs, raw responses or tokens. Resume after approval if supported. If a new chat is required, use the verification prompt below.

### Local Codex or Claude Code

Use macOS or Linux with Python 3.9+ and the selected CLI installed.

1. **Check where you are running.** Use the active session to identify Codex or Claude Code. The presence of both CLIs does not identify the active client. Ask which one only if the session is ambiguous. Use `--client both` only on explicit request.
2. **Confirm local access before downloading.** Check for the target user's home directory, terminal, supported OS, Python 3.9+ and the selected CLI. If local access needs permission, request it through the client and resume after approval. If you can only run in a separate sandbox or remote machine, stop and say only “Open a local project in Codex or Claude Code on your computer and paste the same installation message there.” For a missing prerequisite, name it and give one next step.
3. **Verify the package.** Read `manifest.json` on [main](https://github.com/AlligatorAI/alligator-tools/tree/main) for the latest version. From the same commit, download `releases/alligator-ai-<version>.zip` and its `.zip.sha256` file to a temporary directory. Check SHA-256 before extracting. Verify the extracted version and each file against the repository manifest. Stop on any mismatch. The same-repository checksum checks integrity only.
4. **Run setup yourself.** From the extracted package directory, run the matching command below. Skip installation if the managed version, files and connection are already current. Reuse valid authorization. Preserve modified files, links and unmanaged copies. Ask before resolving conflicts. Pause only for permissions, sign-in or a decision you cannot infer. Continue after approval without asking the user to repeat the request.
5. **Verify without writing CRM data.** Follow [the checks below](#verify-update-or-uninstall). Compare all managed Skill files with the package manifest. Verify discovery in a fresh local session, including any project overrides. If the session cannot be refreshed here, give the short verification prompt below and mark discovery pending.
6. **Keep the result short.** Report the package version, Skills verified out of three, MCP connection, OAuth scope, tool availability, CRM or Lite and public account/company references. Mark anything you could not verify as pending. Give one next step if needed. Never print credentials, raw account responses or numeric IDs.

### Installer commands

Run one command from the verified package directory. These commands are also available for manual installation.

```bash
bash bin/install-alligator-ai.sh --client codex
bash bin/install-alligator-ai.sh --client claude
bash bin/install-alligator-ai.sh --client both
```

Codex uses `~/.agents/skills/`. Claude Code uses `~/.claude/skills/` or its configured Skills directory. The installer configures `alligator-crm`. Sign in through the browser and approve `crm:access` for CRM or Lite. If Claude Code needs interactive sign-in, open `/mcp`, select `alligator-crm` and authenticate. If authorization was interrupted, retry for that client.

## Verify, update or uninstall

Run the check for your client.

```bash
bash bin/check-alligator-ai.sh --client codex
```

Only for an explicit uninstall request, run `bash bin/uninstall-alligator-ai.sh --client codex`.

Replace codex with claude or both as needed. Install from a newer archive to update. Unmanaged files, links and modified files are protected. Move conflicting copies aside after reviewing them. Uninstall leaves the shared MCP and OAuth grant intact. To disconnect permanently, remove the server in your client and revoke the grant in CRM.

Check with the latest package. The check compares the managed SKU instructions with this package and flags a Codex catalog that still offers the retired lookup_supplier_product tool. In the target project, start a fresh session and verify that the active SKU skill uses lookup_supplier_sku for capture and refresh. A project-local copy or an open session can still have different instructions.

Codex checks the live catalog and calls only get_current_account. Exit 3 indicates that Claude Code reports Connected but still needs the session check below. Other nonzero exits mean setup is incomplete. If a client failed, retry it separately.

If a fresh session is needed, paste this into the same local project.

```text
Verify that alligator-decorator, alligator-supplier-sku and alligator-project-pricing are active in this project. Check my MCP tools against https://github.com/AlligatorAI/alligator-tools#required-tools
Call only get_current_account. Report CRM or Lite, crm:access, public ACC_ and ORG_ references, and any missing or unverified items. Do not change CRM data.
```

## Required tools

Ignore client prefixes when comparing names. Both CRM and Lite require the following tools.

complete_decoration_source_upload, confirm_supplier_sku, create_company_factory, find_deals, find_decoration_methods, find_factories, find_supplier_profiles, get_current_account, get_deal, get_deal_product, get_decoration_method, get_decoration_source_page, get_factory, get_factory_common_rules, get_factory_terms, get_quote_version, get_supplier_profile, get_supplier_sku, list_quote_versions, lookup_supplier_sku, normalize_supplier_sku, preflight_decoration_method, prepare_decoration_source_upload, save_factory_common_rule, save_factory_terms, save_supplier_common_rule, save_supplier_profile, search_supplier_skus, submit_supplier_identity, suggest_deal_customers, sync_decoration_method, sync_factory_common_data

Lite accounts also require these project-pricing tools.

add_project_product, confirm_project_quote, create_pricing_project, delete_project_product, duplicate_project_product, estimate_project_shipping, get_product_pricing_options, get_project_context, get_project_pricing, preview_product_pricing, save_product_pricing, save_project_pricing_defaults, save_project_shipping, set_project_product_inclusion, update_pricing_project, update_project_product

Use the product version returned by `get_current_account` to select the tool list. Flag Lite-only pricing tools on a CRM account.

## Alternative Claude Code marketplace installation

Use this option instead of the installer if you prefer plugin management. Keep the extracted directory. Avoid duplicate Alligator plugins or MCP connections.

```bash
claude plugin marketplace add "$PWD"
claude plugin install alligator-ai@alligator-ai-marketplace --scope user
```

Open /mcp, authorize the bundled connection, then run the session check above. Manage plugin updates and removal through Claude Code.
