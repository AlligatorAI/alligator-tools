# Alligator CRM AI Assistant

Install the Alligator CRM decorator and supplier SKU Skills for Codex or Claude Code.

Ask your AI assistant:

> Please install the Alligator CRM AI Assistant from https://github.com/AlligatorAI/alligator-tools. Install it at the user level, configure the MCP connection, guide me through OAuth authorization, and verify both Skills, required tools and permissions, and the connected CRM account and company.

## Download

[Version 1.0.1](releases/alligator-ai-1.0.1.zip) · [SHA-256](releases/alligator-ai-1.0.1.zip.sha256)

Use macOS or Linux with Python 3.9+ and the selected CLI installed. Verify the archive against a trusted SHA-256 checksum. Extract it and open its directory. Choose one command.

```bash
bash bin/install-alligator-ai.sh --client codex
bash bin/install-alligator-ai.sh --client claude
bash bin/install-alligator-ai.sh --client both
```

Sign in to Alligator CRM Lite in your browser and approve `crm:access`. Never share tokens. The CLI manages sign-in. If authorization stops, repeat the command. Use /mcp to authenticate if CLI login is unavailable.

The installer adds alligator-decorator for factory price sheets and alligator-supplier-sku for supplier websites. Codex uses ~/.agents/skills and Claude Code uses ~/.claude/skills or its configured directory. Open a fresh session. Check for older project-local copies if discovery differs across projects.

## Verify, update or uninstall

```bash
bash bin/check-alligator-ai.sh --client codex
bash bin/uninstall-alligator-ai.sh --client codex
```

Replace codex with claude or both as needed. Install from a newer archive to update. Unmanaged files, links and modified files are protected. Move conflicting copies aside after reviewing them. Uninstall leaves the shared MCP and OAuth grant intact. To disconnect permanently, remove the server in your client and revoke the grant in CRM.

Codex checks the live catalog and calls only get_current_account. Exit 3 indicates that Claude Code reports Connected but still needs the session check below. Other nonzero exits mean setup is incomplete. If a client failed, retry it separately.

Ask the AI in a new session to perform this check.

> Verify discovery of alligator-decorator and alligator-supplier-sku. Compare the Alligator CRM MCP catalog against the required tools below, ignoring client prefixes. Call only get_current_account. Report the account ID, company ID, whether crm:access is granted and missing tools. If discovery is unavailable, report unverified. Do not write CRM data.

complete_decoration_source_upload, confirm_supplier_sku, create_company_factory, find_decoration_methods, find_factories, find_supplier_profiles, get_current_account, get_decoration_method, get_decoration_source_page, get_factory, get_factory_common_rules, get_factory_terms, get_supplier_profile, lookup_supplier_sku, normalize_supplier_sku, prepare_decoration_source_upload, save_factory_common_rule, save_factory_terms, save_supplier_common_rule, save_supplier_profile, submit_supplier_identity, sync_decoration_method

## Alternative Claude Code marketplace installation

Use this option instead of the installer if you prefer plugin management. Keep the extracted directory. Avoid duplicate Alligator plugins or MCP connections.

```bash
claude plugin marketplace add https://github.com/AlligatorAI/alligator-tools
claude plugin install alligator-ai@alligator-ai-marketplace --scope user
```

Open /mcp, authorize the bundled connection, then run the session check above. Manage plugin updates and removal through Claude Code.
