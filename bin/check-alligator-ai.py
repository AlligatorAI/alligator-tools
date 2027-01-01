"""Read the current Codex inventory without starting a model turn."""
import json
import re
from pathlib import Path
import queue
import runpy
import threading
import time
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


def connection_error(error):
    # Only an explicit authentication failure can start a browser sign-in.
    # A transport error, denied action or billing restriction cannot be fixed by login.
    details = error if isinstance(error, dict) else {}
    nested = details.get("data")
    codes = [details.get("code"), details.get("error")]
    if isinstance(nested, dict):
        codes.extend([nested.get("code"), nested.get("error")])
    message = str(details.get("message", error if isinstance(error, str) else ""))
    if "MCP_BILLING_ACCESS_REQUIRED" in codes or "MCP_BILLING_ACCESS_REQUIRED" in message:
        sys.exit("Account access requires a billing review. Sign-in was not retried.")
    if any(code in ("MCP_TOKEN_REQUIRED", "MCP_SCOPE_REQUIRED", "invalid_token", "invalid_grant",
                    "notLoggedIn") for code in codes) or re.search(
            r"\b(?:not logged in|authentication required|invalid_token|MCP_TOKEN_REQUIRED|"
            r"access token (?:has )?expired|token expired|invalid_grant)\b", message, re.I):
        sys.exit(4)
    sys.exit("Live account check failed. Check connectivity and server availability. No login attempted.")


def inspect(proc, timeout_seconds=50):
    messages = queue.Queue()
    deadline = time.monotonic() + timeout_seconds

    def read_messages():
        try:
            for line in proc.stdout:
                messages.put(line)
        finally:
            messages.put(None)

    threading.Thread(target=read_messages, daemon=True).start()
    def call(i, method, **params):
        proc.stdin.write(json.dumps(dict(id=i, method=method, params=params)) + "\n")
        proc.stdin.flush()
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError()
            try:
                line = messages.get(timeout=remaining)
            except queue.Empty:
                raise TimeoutError() from None
            if line is None:
                raise EOFError()
            msg = json.loads(line)
            if "method" in msg:
                if "id" in msg:
                    sys.exit("Unexpected approval request. Check /mcp.")
                continue
            if msg.get("id") == i:
                if "error" in msg and method in ("mcpServerStatus/list", "mcpServer/tool/call"):
                    connection_error(msg["error"])
                return msg["result"]
        raise EOFError()

    call(1, "initialize", clientInfo=dict(name="alligator_check", version="1"),
         capabilities=dict(experimentalApi=True))
    proc.stdin.write('{"method":"initialized","params":{}}\n')
    thread = call(2, "thread/start", ephemeral=True, approvalPolicy="never",
                  sandbox="read-only")["thread"]["id"]
    result = call(3, "mcpServerStatus/list", threadId=thread, serverName="alligator-pricing",
                  detail="full")
    matches = [x for x in result["data"] if x["name"] == "alligator-pricing"]
    if len(matches) != 1:
        sys.exit("Alligator Pricing MCP discovery incomplete. Check the active client configuration. No login attempted.")
    server = matches[0]
    if server.get("authStatus") == "notLoggedIn":
        sys.exit(4)
    if "get_current_account" not in server.get("tools", {}):
        sys.exit("get_current_account unavailable in this catalog. Check MCP startup. No login attempted.")
    data = call(4, "mcpServer/tool/call", threadId=thread, server="alligator-pricing",
                tool="get_current_account", arguments={})
    account = data.get("structuredContent")
    if not account:
        raw = data["content"][0]["text"]
        try:
            account = json.loads(raw)
        except ValueError:
            if data.get("isError"):
                connection_error(raw)
            raise
    if data.get("isError"):
        connection_error(account)
    if not isinstance(account, dict) or not isinstance(account.get("scopes"), list):
        sys.exit("Invalid live account response. Verification incomplete.")
    if "crm:access" not in account["scopes"]:
        sys.exit(4)
    product = account.get("productCode")
    if product is None:
        product = {"LITE": "PRICING", "CRM": "WORKSPACE"}.get(account.get("productVersion"))
    if product not in ("PRICING", "WORKSPACE"):
        sys.exit("Product version unavailable. Reconnect in /mcp.")
    product_name = "Alligator Pricing" if product == "PRICING" else "Alligator workspace"
    if product == "WORKSPACE" and LITE_REQUIRED.intersection(server["tools"]):
        sys.exit("Unexpected automatic pricing tools for this account. Reconnect in /mcp.")
    required = COMMON_REQUIRED | (LITE_REQUIRED if product == "PRICING" else set())
    missing = required.difference(server["tools"])
    if missing:
        sys.exit("Missing tools: " + ", ".join(sorted(missing)) + ". Reconnect in /mcp.")
    if "lookup_supplier_product" in server["tools"]:
        sys.exit("Retired SKU tool lookup_supplier_product is still listed. Check the server version "
                 "and reopen the session after the catalog updates.")
    account_id, company_id = account["accountId"], account["companyId"]
    if (type(account_id) is int and type(company_id) is int
            and account_id > 0 and company_id > 0):
        print(f"{len(server['tools'])} tools available\n{product_name}. Access granted. Legacy account and company IDs hidden.")
        return
    if not (re.fullmatch(r"ACC_[A-Z2-7]{16}", account_id)
            and re.fullmatch(r"ORG_[A-Z2-7]{16}", company_id)):
        sys.exit("Invalid account identity. Check the MCP connection.")
    print(f"{len(server['tools'])} tools available\n{product_name}. Access granted. Account {account_id}, company {company_id}.")


def stop_process(proc):
    # npm clients may launch a native child which inherits the JSON-RPC pipe.
    # End that tree on Windows before closing pipes, or cleanup can remain blocked.
    if proc.poll() is None:
        if sys.platform == "win32":
            try:
                subprocess.run(["taskkill.exe", "/PID", str(proc.pid), "/T", "/F"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
            except (OSError, subprocess.TimeoutExpired):
                pass
        if proc.poll() is None:
            proc.kill()
    proc.wait()
    proc.stdin.close()
    proc.stdout.close()


def main(command=None):
    proc = None
    try:
        if command is None:
            helpers = runpy.run_path(str(Path(__file__).with_name("alligator-client.py")))
            helpers["require_local_runtime"]()
            command = helpers["resolve_client"]("codex")
        print("Alligator Pricing MCP. Independent Codex check. Current conversation verification pending.", flush=True)
        proc = subprocess.Popen(command("app-server"), stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                                encoding="utf-8", errors="replace")
        inspect(proc)
    except (KeyError, ValueError, TypeError, IndexError, EOFError, OSError):
        sys.exit("Live check incomplete. Check the Codex version, OAuth and /mcp.")
    finally:
        if proc is not None:
            stop_process(proc)


if __name__ == "__main__":
    main()
