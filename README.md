# Install Alligator AI Assistant

Open a **local project in Codex or Claude Code** on the computer where you want to install Alligator. The session needs access to your files and terminal. Use macOS or Linux with Python 3.9+ and the CLI for your chosen app.

## Copy installation prompt

Copy the entire message below and paste it into that session. Your assistant will set up Alligator for your user account across projects. Approve any local permission requests and sign in to Alligator CRM in your browser when prompted.

```text
Install or update Alligator AI Assistant for the client I’m using now.
Follow “Installation Instructions for AI Agents” at https://github.com/AlligatorAI/alligator-tools#installation-instructions-for-ai-agents
Check local access first. If this session can’t reach my computer, just tell me to open a local project in Codex or Claude Code and paste this same message there.
Otherwise, download and verify the latest package, install all three Skills at user level, configure MCP, and guide me through sign-in. Run the setup yourself and continue after approvals. Verify the Skills, tools, account and company without changing CRM data. Keep the result short and tell me what still needs attention.
```

If you started in a web chat or remote workspace without access to your computer, paste the same message into a local session. You never need to paste passwords or access tokens into chat.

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
