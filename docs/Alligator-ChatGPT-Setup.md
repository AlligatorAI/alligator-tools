# Set up Alligator Pricing MCP in ChatGPT for the first time

**Open [ChatGPT Plugins](https://chatgpt.com/plugins) → + → Add custom MCP server.** Alligator Pricing MCP connects privately through your workspace. You won’t find it by searching the public plugin directory.

You’ll connect your Alligator account and run a read-only check. The connection lets ChatGPT use approved account tools. Remote instructions guide ChatGPT through decorator pricing, supplier products and project quotes.

## Before you start

- Use ChatGPT **in a web browser**. Select the Business, Enterprise or Edu workspace where you want to use Alligator. Your workspace must allow custom MCP connections.
- Have your Alligator Pricing sign-in ready. Check which company account you intend to use.
- You won’t need Terminal, a desktop installer or full access to your computer.

## Step 1. Add a custom MCP server

1. Open [Plugins](https://chatgpt.com/plugins) in your ChatGPT workspace.
2. Select **+**, then **Add custom MCP server**. In the older interface, open **Workspace settings → Apps → Create**.
3. When the connection form opens, continue to Step 2.

**Can’t see the option?** In Business, an owner or administrator must create the connection. In Enterprise and Edu, an authorized developer can also create and test it. Only an owner or administrator can publish it for other members. Send your administrator this guide with the following request.

> Please add Alligator Pricing MCP as a custom MCP server in our ChatGPT workspace using the settings in Step 2. Please give me access to the connection.

**If your administrator has already set it up**, skip the creation form. Open **Settings → Plugins**, select the workspace’s **Alligator Pricing MCP** connection and choose **Connect**. Follow the sign-in instructions in Step 3. If you’re already connected, go to Step 4.

## Step 2. Enter the Alligator connection settings

Use these values in the custom server form. Expand the OAuth settings if needed.

| Setting | Value |
| --- | --- |
| Name | Alligator Pricing MCP |
| Server URL | `https://heyalligator.ai/mcp` |
| Authentication | OAuth with a predefined public client and PKCE |
| Client ID | `alligator-mcp-chatgpt` |
| Client secret | Leave blank. If required, stop and contact your administrator. |
| Scope, if shown | `crm:access` |
| Expected callback | `https://chatgpt.com/connector_platform_oauth_redirect` |

The callback is for comparison only. If ChatGPT shows a different URL or does not offer a predefined client, stop and ask Alligator support to verify compatibility. Keep the server URL unchanged.

## Step 3. Authorize your Alligator account

1. Review the warning. If you accept it, select the acknowledgment checkbox and choose **Create as a plugin**. In the older interface, select **Scan Tools**. This creates a private connection without listing Alligator in the public directory.
2. When ChatGPT prompts you to connect, choose **Connect** if shown. Sign in on the Alligator page with the account for the intended company.
3. Review **Use Alligator Pricing MCP** (`crm:access`). Depending on your role, access can include creating, editing or deleting records. Approve only if you agree. Never paste your password, login code or token into chat.
4. Return to ChatGPT and wait for tool discovery to finish. If you’re setting up the server, confirm that `get_current_account` appears in the tool list.

**Sharing with a team?** Review which actions members may use. Test the connection privately with the prompt in Step 4. An administrator or owner then publishes the connection to the intended members. Each member signs in to their own Alligator account.

See [OpenAI’s custom MCP setup guide](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt) and [OAuth callback requirements](https://developers.openai.com/apps-sdk/build/auth/).

## Step 4. Verify the workflow tools

Start a new conversation with Alligator Pricing MCP enabled. Ask for a read-only check.

> Show my current Alligator account and available workflow tools. Do not start an import, change records or request shipping rates.

Check the account and company. Look for `capture_supplier_sku` and `import_decorator_pricing`. Alligator Pricing accounts with full access also have `price_project`. The connector returns instructions for each step. No local files or Skill downloads are required.

For multiple price sheets, list all originals at the start and upload each in order. Follow the upload link if your assistant cannot transfer the original. Sign in with the same Alligator account. After upload, return to the chat. If the assistant has paused, say “Continue my import.” To recover a task in a new conversation, ask for your active workflows and select the correct one.

## Troubleshooting

If the workflow tools are missing, refresh the connector’s tool list, check workspace permissions and reconnect with the intended account. If an operation has an unknown outcome, check the saved record before retrying.

## Disconnect Alligator Pricing MCP

Disconnect the connector. In Alligator, open **MCP authorizations** and revoke the matching authorization.
