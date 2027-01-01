# Set up Alligator Pricing MCP in Claude Cowork for the first time

**Start with [Claude Connectors](https://claude.ai/customize/connectors).** You’ll add Alligator Pricing MCP as a custom web connector, sign in to your Alligator account and enable three Skills. You can do this without a public directory listing, a terminal or the Claude Code installer.

The connector gives Cowork access to approved account tools. The Skills guide Cowork through decorator pricing, supplier products and project quotes. Set up the connection first so you can verify which account Cowork will use.

**Updating an existing connection?** Check that its server URL is `https://heyalligator.ai/mcp`. If it uses the former address, update the connection or ask your workspace administrator to replace it, then sign in again.

## Before you start

- Sign in to Claude with the same account and organization you use in **Cowork**. If you open a link in a browser, check that it uses the same account as your desktop app.
- Have your Alligator Pricing sign-in ready. Confirm which company you intend to use.
- You'll need access to Cowork, custom web connectors and Skills. Claude Free can add one custom connector. If your organization manages these settings, ask an owner for help with restricted steps.

## Step 1. Add a custom connector

Choose the path that matches your Claude account.

| Your role | Where to start |
| --- | --- |
| Individual user | Open [Claude Connectors](https://claude.ai/customize/connectors) or [Plugins](https://claude.ai/plugins). Select **Add → Add custom connector**, then continue to Step 2. |
| Team or Enterprise owner | Open [Organization settings → Connectors](https://claude.ai/admin-settings/connectors). Select **Add → Custom → Web**, then continue to Step 2. An Enterprise administrator with the appropriate library permissions can also do this. |
| Team or Enterprise member | Ask your owner to complete Steps 1 and 2. Once they make the connector available, go to Step 3 to sign in with your own account. |

**If the connector already exists**, skip Step 2. Each user still needs to check their own connection in Step 3.

You can send this request to your organization owner.

> Please add `https://heyalligator.ai/mcp` as a custom web connector in our Claude organization. Keep Claude’s detected OAuth settings. Please allow me to connect my own account and either enable Skill uploads or share the three Skills in Step 4.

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

## Step 4. Download and enable the three Skills

### Allow Skills in Claude

- **Individual users** — Open **Settings → Capabilities**. Enable **Code execution and file creation**, also called **Create and edit files** in some versions.
- **Team and Enterprise users** — If Skills are unavailable, ask an owner to check **Organization settings → Plugins & skills → Policy**. The organization must allow Skills and cloud code execution and file creation.

If your organization already shared the Skills, open [Your Skills](https://claude.ai/customize/skills/yours), find the shared entries and turn them on. Skip the downloads for any Skills you already have.

### Download the individual ZIP files

These links point to the [AlligatorAI v1.2.19 release files](https://github.com/AlligatorAI/alligator-tools/tree/main/releases). Keep each ZIP intact. Review the source and contents before approving installation.

| Download | What it helps you do |
| --- | --- |
| [alligator-decorator](https://raw.githubusercontent.com/AlligatorAI/alligator-tools/main/releases/alligator-decorator-1.2.20.zip) | Read decorator price sheets and identify charges and factory rules. |
| [alligator-supplier-sku](https://raw.githubusercontent.com/AlligatorAI/alligator-tools/main/releases/alligator-supplier-sku-1.2.19.zip) | Identify suppliers and capture product details, prices and SKU information. |
| [alligator-project-pricing](https://raw.githubusercontent.com/AlligatorAI/alligator-tools/main/releases/alligator-project-pricing-1.2.19.zip) | Prepare project pricing and quotes in Alligator Pricing. Automatic pricing requires the matching account access. |

### Upload one ZIP at a time

1. Open [Plugins](https://claude.ai/plugins) in Claude’s sidebar. Select **Add → Upload plugin**. This option accepts a ZIP containing a Skill folder.
2. Choose `alligator-decorator-1.2.20.zip` and follow the review prompts.
3. Repeat for `alligator-supplier-sku-1.2.19.zip` and `alligator-project-pricing-1.2.19.zip`.
4. Check **Your plugins** or [Your Skills](https://claude.ai/customize/skills/yours). Confirm that all three names match the table and each Skill is enabled.

**If your sidebar shows Customize**, use **Customize → Skills → + → Create skill → Upload a skill** for each ZIP instead. Use only one upload method. Attaching a ZIP to a Cowork conversation or saving a file card does not enable the Skill.

See [Anthropic’s guide to uploading and enabling Skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

## Step 5. Verify the complete setup

Start a new Cowork task in the same organization. Paste the following message.

```text
Verify my Alligator Pricing MCP setup in Claude Cowork. Inspect the available connector tools and call only get_current_account. Report the account’s product name, crm:access and the public ACC_ and ORG_ references. Check whether alligator-decorator, alligator-supplier-sku and alligator-project-pricing are enabled for this task. Mark anything you cannot inspect as unverified. Do not use a terminal, open local files, show raw responses, upload anything or change CRM data.
```

### What a successful check looks like

- **Connection** — Cowork reaches Alligator Pricing MCP and returns the same account and company references as Step 3.
- **Permissions** — The granted scope includes `crm:access`. Account permissions and organization policies still apply. Project pricing tools require automatic pricing access.
- **Skills** — All three Skills are enabled. If Cowork cannot inspect the list, verify the toggles in Step 4 yourself.

This check does not test file transfers, price sheet imports or write actions. Confirm that your workflow supports file uploads before relying on it for a live order.

## Troubleshooting

| Symptom | Next step |
| --- | --- |
| No option to add a custom connector | Confirm your Claude organization. Ask an owner to add the web connector if your role is restricted. |
| Claude says the URL already exists | Use the existing connection in Step 3. If it belongs to your organization, ask the owner to grant access. |
| No sign-in window appears | Open the connector and click **Connect**. If it already shows as connected, run the account check in Step 3. |
| Claude asks for a client ID or secret on a new connection | Check the URL in Step 2 and look for **Claude’s OAuth client (CIMD)**. If Claude still asks for credentials with that option selected, contact Alligator support. |
| Sign-in fails or the wrong company appears | Stop before importing. Check the connection settings in Step 2 and sign in with the intended Alligator account. |
| Claude says your account cannot receive replies | Complete Anthropic’s account verification from Claude, then repeat the read-only account check in Step 3. |
| Cowork cannot see the tools | Verify the connector is enabled for the task. Start a new task in the same organization. Ask the owner to review access if the issue persists. |
| ZIP files appear in the conversation only | Upload each ZIP through the menu in Step 4, then check its toggle. |
| Another pricing Skill handles a quote | Name `alligator-project-pricing` explicitly in your request. Review any overlapping Skills before disabling them. |
| Claude asks you to run a local installer | Stay in Cowork and use the web connector in Step 1. You do not need a command-line installation. |

## Disconnect Alligator Pricing MCP

Open [Your connectors](https://claude.ai/customize/connectors/yours) and disconnect your Alligator account. In Alligator, open **MCP authorizations** and revoke the matching **Claude (claude.ai)** or existing **Claude Cowork** authorization. Disable the three Skills separately in Claude. Leave shared organization connections in place for other members.
