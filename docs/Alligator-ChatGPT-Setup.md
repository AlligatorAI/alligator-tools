# Set up Alligator Pricing MCP in ChatGPT for the first time

**Open [ChatGPT Plugins](https://chatgpt.com/plugins) → + → Add custom MCP server.** Alligator Pricing MCP connects privately through your workspace. You won’t find it by searching the public plugin directory.

You’ll connect your Alligator account, install three Skills and run a read-only check. The connection lets ChatGPT use approved account tools. The Skills guide ChatGPT through decorator pricing, supplier products and project quotes.

**Updating an existing connection?** Check that its server URL is `https://heyalligator.ai/mcp`. If it uses the former address, update the connection or ask your workspace administrator to replace it, then sign in again.

## Before you start

- Use ChatGPT **in a web browser**. Select the Business, Enterprise or Edu workspace where you want to use Alligator. Your workspace must allow custom MCP connections and Skills.
- Have your Alligator Pricing sign-in ready. Check which company account you intend to use.
- You won’t need Terminal, a desktop installer or full access to your computer.

## Step 1. Add a custom MCP server

1. Open [Plugins](https://chatgpt.com/plugins) in your ChatGPT workspace.
2. Select **+**, then **Add custom MCP server**. In the older interface, open **Workspace settings → Apps → Create**.
3. When the connection form opens, continue to Step 2.

**Can’t see the option?** In Business, an owner or administrator must create the connection. In Enterprise and Edu, an authorized developer can also create and test it. Only an owner or administrator can publish it for other members. Send your administrator this guide with the following request.

> Please add Alligator Pricing MCP as a custom MCP server in our ChatGPT workspace using the settings in Step 2. Please give me access to the connection and allow me to install the three Skills in Step 4, or share approved copies with me.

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

**Sharing with a team?** Review which actions members may use. Test the connection privately with the prompt in Step 5. You can check the account before installing the Skills. An administrator or owner then publishes the connection to the intended members. Each member signs in to their own Alligator account.

See [OpenAI’s custom MCP setup guide](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt) and [OAuth callback requirements](https://developers.openai.com/apps-sdk/build/auth/).

## Step 4. Download and install all three Skills

Stay in the same ChatGPT workspace. Download each ZIP separately from the table below. The files come from the [AlligatorAI repository](https://github.com/AlligatorAI/alligator-tools/tree/main/releases), version **v1.2.20**. If your administrator has shared the Skills, use those copies instead.

| Download | What it helps you do |
| --- | --- |
| [alligator-decorator](https://raw.githubusercontent.com/AlligatorAI/alligator-tools/main/releases/alligator-decorator-1.2.22.zip) | Read decorator price sheets and identify charges and factory rules. |
| [alligator-supplier-sku](https://raw.githubusercontent.com/AlligatorAI/alligator-tools/main/releases/alligator-supplier-sku-1.2.22.zip) | Identify suppliers and capture product details, prices and SKU information. |
| [alligator-project-pricing](https://raw.githubusercontent.com/AlligatorAI/alligator-tools/main/releases/alligator-project-pricing-1.2.22.zip) | Prepare project pricing and quotes in Alligator Pricing. Automatic pricing requires the matching account access. |

1. Review the source and contents of each file. Keep the original ZIP files intact.
2. Open **Plugins → Skills** in ChatGPT. Choose **Add → Upload from your computer**.
3. Select `alligator-decorator-1.2.22.zip`. Review the prompts and approve installation if you trust the Skill.
4. Repeat the upload and installation for `alligator-supplier-sku-1.2.22.zip` and `alligator-project-pricing-1.2.22.zip`.

**Using shared copies?** Under **Skills**, open **Shared with me** or **Shared by** your workspace. Open the **…** menu for each Skill and select **Install**. Skip any Skill you already installed.

**Check your work.** Open **Skills → Installed** and confirm all three names match the table. If a Skill appears only in **Created by me**, open its menu and choose **Install** if offered. Attaching ZIP files to a chat does not install them. See [OpenAI’s guide to Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).

## Step 5. Verify the connection and Skills

Start a new chat in the same workspace. Select **Alligator Pricing MCP** from the available tools if needed. Paste the following message.

```text
Check Alligator Pricing MCP in ChatGPT only. Inspect the available tools and call only get_current_account. Report the account’s product name, whether crm:access is granted, and only the public ACC_ and ORG_ references. Check whether alligator-decorator, alligator-supplier-sku and alligator-project-pricing are installed and available. Mark anything you cannot see as unverified. Do not show raw responses, use a terminal, upload files or change CRM data.
```

### What a successful check looks like

- **Account** — The call succeeds, the product matches your account, and the public account and company references match the intended connection. If unsure, confirm with your administrator before importing anything.
- **Access** — ChatGPT confirms `crm:access`. Workspace and company permissions still apply. A successful account check does not verify every write action.
- **Skills** — All three appear under **Installed**. If ChatGPT cannot inspect this list, check it yourself. Project pricing tools require automatic pricing access.

## Troubleshooting

| Symptom | Next step |
| --- | --- |
| No **Add custom MCP server** option | Check the selected workspace and send the request in Step 1 to its administrator. |
| The form requires a secret or shows a different callback | Stop and ask Alligator support to verify the settings in Step 2. Never enter your account password as a client secret. |
| No sign-in prompt appears | Check the new connection’s status. If connected, run Step 5. Otherwise open the connection and select **Connect**. Ask your administrator to confirm access if it’s unavailable. |
| The account or company is wrong | Stop before importing. Disconnect and reconnect with the correct account, then repeat Step 5. |
| **Skills** or **Upload** is missing | Ask your administrator to confirm Skill access or share the three approved Skills. |
| A ZIP is rejected | Confirm you selected one original Skill ZIP from Step 4. If it still fails, share the error message with your administrator without including account details. |
| Tools are missing after sign-in | Start a new chat. If tools are still missing, ask your administrator to refresh the tool list and review action permissions. |
| ChatGPT asks for computer access | Decline the request and follow Step 1 in your browser. |

## Disconnect Alligator Pricing MCP

Disconnect Alligator Pricing MCP in ChatGPT. In Alligator, open **MCP authorizations** and revoke the matching ChatGPT authorization. Manage the three installed Skills separately in ChatGPT.
