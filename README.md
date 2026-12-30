# Alligator AI for Codex and Claude Code

Use macOS or Linux with Python 3.9+ and the selected CLI installed. Verify the archive against a trusted SHA-256 checksum. Extract it and open its directory. Choose one command.

```bash
bash bin/install-alligator-ai.sh --client codex
bash bin/install-alligator-ai.sh --client claude
bash bin/install-alligator-ai.sh --client both
```

Sign in to Alligator CRM in your browser and approve `crm:access`. The same scope is available to CRM and Lite accounts. Never share tokens. The CLI manages sign-in. If authorization stops, repeat the command. Use /mcp to authenticate if CLI login is unavailable.

The installer adds alligator-decorator for factory price sheets, alligator-supplier-sku for supplier identity, supplier-wide data and supplier websites, and alligator-project-pricing for the Project → Product → quote workflow. The pricing skill can start from a quote request, route missing prerequisites to the capture skills and resume after readback. Codex uses ~/.agents/skills and Claude Code uses ~/.claude/skills or its configured directory. Open a fresh session. Check for older project-local copies if discovery differs across projects.

## What happens when you ask to import

Ask once, for example “Import this price sheet into CRM” or “Import this SKU and add 100 blanks to Project A.” The agent checks the target and existing data, completes the requested steps, then reads back the result. If a decision is missing, it asks about that decision and continues after your answer. It reports optional gaps with the result.

Use “Preview only” to review a file or product without uploading or saving it. An estimate alone does not authorize changes. Carrier requests, draft replacement, deletion and formal quote confirmation still need separate approval. Your client's permission prompts still apply.

## Verify, update or uninstall

```bash
bash bin/check-alligator-ai.sh --client codex
bash bin/uninstall-alligator-ai.sh --client codex
```

Replace codex with claude or both as needed. Install from a newer archive to update. Unmanaged files, links and modified files are protected. Move conflicting copies aside after reviewing them. Uninstall leaves the shared MCP and OAuth grant intact. To disconnect permanently, remove the server in your client and revoke the grant in CRM.

Check with the latest package. The check compares the managed SKU instructions with this package and flags a Codex catalog that still offers the retired lookup_supplier_product tool. In the target project, start a fresh session and verify that the active SKU skill uses lookup_supplier_sku for capture and refresh. A project-local copy or an open session can still have different instructions.

Codex checks the live catalog and calls only get_current_account. Exit 3 indicates that Claude Code reports Connected but still needs the session check below. Other nonzero exits mean setup is incomplete. If a client failed, retry it separately.

Ask the AI in a new session to perform this check.

> Verify discovery of alligator-decorator, alligator-supplier-sku and alligator-project-pricing. Compare the Alligator CRM MCP catalog against the required tools below, ignoring client prefixes. Call only get_current_account. Report only the public ACC_ and ORG_ references (hide legacy numeric IDs), whether crm:access is granted and missing tools. If discovery is unavailable, report unverified. Do not write CRM data.

complete_decoration_source_upload, confirm_supplier_sku, create_company_factory, find_deals, find_decoration_methods, find_factories, find_supplier_profiles, get_current_account, get_deal, get_deal_product, get_decoration_method, get_decoration_source_page, get_factory, get_factory_common_rules, get_factory_terms, get_quote_version, get_supplier_profile, get_supplier_sku, list_quote_versions, lookup_supplier_sku, normalize_supplier_sku, preflight_decoration_method, prepare_decoration_source_upload, save_factory_common_rule, save_factory_terms, save_supplier_common_rule, save_supplier_profile, search_supplier_skus, submit_supplier_identity, suggest_deal_customers, sync_decoration_method, sync_factory_common_data

For a Lite account, the check must also find these project-pricing tools:

add_project_product, confirm_project_quote, create_pricing_project, delete_project_product, duplicate_project_product, estimate_project_shipping, get_product_pricing_options, get_project_context, get_project_pricing, preview_product_pricing, save_product_pricing, save_project_pricing_defaults, save_project_shipping, set_project_product_inclusion, update_pricing_project, update_project_product

CRM accounts use the common tools and quote-history tools only. Lite accounts use the common tools, the saved-SKU detail tool and the project-pricing tools. The server chooses the catalog from the verified account returned by `get_current_account`; do not infer the product version from a screenshot or user text.

## Alternative Claude Code marketplace installation

Use this option instead of the installer if you prefer plugin management. Keep the extracted directory. Avoid duplicate Alligator plugins or MCP connections.

```bash
claude plugin marketplace add "$PWD"
claude plugin install alligator-ai@alligator-ai-marketplace --scope user
```

Open /mcp, authorize the bundled connection, then run the session check above. Manage plugin updates and removal through Claude Code.
