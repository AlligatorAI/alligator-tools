# Set up Alligator Pricing MCP in Claude Cowork for the first time

**Start with [Claude Connectors](https://claude.ai/customize/connectors).** You’ll add Alligator Pricing MCP as a custom web connector and sign in to your Alligator account. You can do this without a public directory listing, a terminal or the Claude Code installer.

The connector gives Cowork access to approved account tools. Remote instructions guide Cowork through decorator pricing, supplier products and project quotes. Set up the connection first so you can verify which account Cowork will use.

## Before you start

- Sign in to Claude with the same account and organization you use in **Cowork**. If you open a link in a browser, check that it uses the same account as your desktop app.
- Have your Alligator Pricing sign-in ready. Confirm which company you intend to use.
- You'll need access to Cowork and custom web connectors. Claude Free can add one custom connector. If your organization manages these settings, ask an owner for help with restricted steps.

## Step 1. Add a custom connector

Choose the path that matches your Claude account.

| Your role | Where to start |
| --- | --- |
| Individual user | Open [Claude Connectors](https://claude.ai/customize/connectors) or [Plugins](https://claude.ai/plugins). Select **Add → Add custom connector**, then continue to Step 2. |
| Team or Enterprise owner | Open [Organization settings → Connectors](https://claude.ai/admin-settings/connectors). Select **Add → Custom → Web**, then continue to Step 2. An Enterprise administrator with the appropriate library permissions can also do this. |
| Team or Enterprise member | Ask your owner to complete Steps 1 and 2. Once they make the connector available, go to Step 3 to sign in with your own account. |

**If the connector already exists**, skip Step 2. Each user still needs to check their own connection in Step 3.

You can send this request to your organization owner.

> Please add `https://heyalligator.ai/mcp` as a custom web connector in our Claude organization. Keep Claude’s detected OAuth settings. Please allow me to connect my own account.

## Step 2. Configure Alligator Pricing MCP

1. Paste `https://heyalligator.ai/mcp` and select **Continue** if shown.
2. Use **Alligator Pricing MCP** if Claude offers a name field. Keep the detected **OAuth** and **Claude’s OAuth client (CIMD)** settings. Some versions label the client option **Use Claude’s published identity**. The URL is the only connection value you need to enter.
3. Select **Add**, then sign in and review access in Step 3.

See [Anthropic’s custom connector instructions](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp).

## Step 3. Connect and verify your account

1. If no sign-in page opened after **Add**, open the Alligator Pricing MCP connector in [Claude Connectors](https://claude.ai/customize/connectors) and click **Connect**. If already connected under an older label, reuse the connection.
2. On the Alligator sign-in page, choose the account for the intended company. Review **Use Alligator Pricing MCP** (`crm:access`). Depending on your role, this can include creating, editing or deleting records. Approve only if you agree.
3. Return to Claude and check the connection status. Open a new **Cowork** task. If the composer has a **+ → Connectors** menu, make sure **Alligator Pricing MCP** is enabled for this task.
4. Paste this read-only check into Cowork.

```text
Use the Alligator Pricing MCP connector in Claude Cowork. Call only get_current_account. Report the account’s product name, whether crm:access is granted, and only the public ACC_ and ORG_ references. If the connector is unavailable, stop and tell me what is missing. Do not show raw responses, inspect local files, run commands or change CRM data.
```

**Continue when** the account check succeeds, the product matches your account and the company is correct. If you’re unsure about the public references, confirm them with your administrator. Never paste passwords, sign-in codes or access tokens into Cowork.

## Step 4. Verify the workflow tools

Start a new conversation with Alligator Pricing MCP enabled. Ask for a read-only check.

> Show my current Alligator account and available workflow tools. Do not start an import, change records or request shipping rates.

Check the account and company. Look for `capture_supplier_sku` and `import_decorator_pricing`. Alligator Pricing accounts with full access also have `price_project`. The connector returns instructions for each step. No local files or Skill downloads are required.

For multiple price sheets, list all originals at the start and upload each in order. Follow the upload link if your assistant cannot transfer the original. Sign in with the same Alligator account. After upload, return to the chat. If the assistant has paused, say “Continue my import.” To recover a task in a new conversation, ask for your active workflows and select the correct one.

## Troubleshooting

If the workflow tools are missing, refresh the connector’s tool list, check workspace permissions and reconnect with the intended account. If an operation has an unknown outcome, check the saved record before retrying.

## Disconnect Alligator Pricing MCP

Disconnect the connector. In Alligator, open **MCP authorizations** and revoke the matching authorization.
