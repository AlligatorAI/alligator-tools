"""Read the current Codex inventory without starting a model turn."""
import json
import re
import signal
import subprocess
import sys

COMMON_REQUIRED = set("""get_current_account find_deals suggest_deal_customers get_deal get_deal_product find_factories get_factory create_company_factory
get_factory_common_rules save_factory_common_rule sync_factory_common_data get_factory_terms save_factory_terms
find_decoration_methods get_decoration_method prepare_decoration_source_upload
complete_decoration_source_upload get_decoration_source_page preflight_decoration_method sync_decoration_method
find_supplier_profiles get_supplier_profile submit_supplier_identity save_supplier_profile
save_supplier_common_rule lookup_supplier_sku normalize_supplier_sku confirm_supplier_sku
search_supplier_skus get_supplier_sku list_quote_versions get_quote_version""".split())
LITE_REQUIRED = set("""get_project_context get_project_pricing get_product_pricing_options
create_pricing_project update_pricing_project add_project_product update_project_product
duplicate_project_product delete_project_product set_project_product_inclusion save_project_shipping
save_project_pricing_defaults preview_product_pricing estimate_project_shipping save_product_pricing
confirm_project_quote""".split())


def timeout(*args):
    raise TimeoutError()


def inspect(proc):
    def call(i, method, **params):
        proc.stdin.write(json.dumps(dict(id=i, method=method, params=params)) + "\n")
        proc.stdin.flush()
        for line in proc.stdout:
            msg = json.loads(line)
            if "method" in msg:
                if "id" in msg:
                    sys.exit("Unexpected approval request. Check /mcp.")
                continue
            if msg.get("id") == i:
                return msg["result"]
        raise EOFError()

    call(1, "initialize", clientInfo=dict(name="alligator_check", version="1"),
         capabilities=dict(experimentalApi=True))
    proc.stdin.write('{"method":"initialized","params":{}}\n')
    thread = call(2, "thread/start", ephemeral=True, approvalPolicy="never",
                  sandbox="read-only")["thread"]["id"]
    result = call(3, "mcpServerStatus/list", threadId=thread, serverName="alligator-crm",
                  detail="full")
    server, = [x for x in result["data"] if x["name"] == "alligator-crm"]
    if server.get("authStatus") == "notLoggedIn":
        sys.exit(4)
    data = call(4, "mcpServer/tool/call", threadId=thread, server="alligator-crm",
                tool="get_current_account", arguments={})
    account = data.get("structuredContent") or json.loads(data["content"][0]["text"])
    if data.get("isError") or "crm:access" not in account["scopes"]:
        sys.exit(4)
    version = account.get("productVersion")
    if version not in ("CRM", "LITE"):
        sys.exit("Product version unavailable. Reconnect in /mcp.")
    if version == "CRM" and LITE_REQUIRED.intersection(server["tools"]):
        sys.exit("Unexpected Lite pricing tools for this CRM account. Reconnect in /mcp.")
    required = COMMON_REQUIRED | (LITE_REQUIRED if version == "LITE" else set())
    missing = required.difference(server["tools"])
    if missing:
        sys.exit("Missing tools: " + ", ".join(sorted(missing)) + ". Reconnect in /mcp.")
    if "lookup_supplier_product" in server["tools"]:
        sys.exit("Retired SKU tool lookup_supplier_product is still listed. Check the server version "
                 "and reopen the session after the catalog updates.")
    account_id, company_id = account["accountId"], account["companyId"]
    if (type(account_id) is int and type(company_id) is int
            and account_id > 0 and company_id > 0):
        print("Verified required tools. Legacy account and company IDs hidden.")
        return
    if not (re.fullmatch(r"ACC_[A-Z2-7]{16}", account_id)
            and re.fullmatch(r"ORG_[A-Z2-7]{16}", company_id)):
        sys.exit("Invalid CRM identity. Check the MCP connection.")
    print(f"Verified required tools. Account {account_id}, company {company_id}.")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, timeout)
    proc = subprocess.Popen(["codex", "app-server"], stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    try:
        signal.alarm(50)
        inspect(proc)
    except (KeyError, ValueError, TypeError, EOFError, OSError):
        sys.exit("Live check incomplete. Check the Codex version, OAuth and /mcp.")
    finally:
        signal.alarm(0)
        proc.kill()
        proc.wait()
