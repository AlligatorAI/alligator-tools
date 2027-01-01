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

COMMON_REQUIRED = {"get_current_account", "capture_supplier_sku", "import_decorator_pricing",
                   "get_workflow_status", "get_workflow_reference", "submit_workflow_evidence",
                   "answer_workflow_questions", "cancel_workflow", "reconcile_workflow"}
LITE_REQUIRED = {"price_project", "save_product_pricing", "estimate_project_shipping", "confirm_project_quote"}
RETIRED = {"lookup_supplier_product", "lookup_supplier_sku", "normalize_supplier_sku",
           "preview_product_pricing", "preflight_decoration_method"}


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

    call(1, "initialize", clientInfo=dict(name="alligator_check", version="2"),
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
    name = account.get("productName")
    product_name = name.strip() if isinstance(name, str) and name.isprintable() and name.strip() else "Current account"
    if product == "WORKSPACE" and LITE_REQUIRED.intersection(server["tools"]):
        sys.exit("Unexpected automatic pricing tools for this account. Reconnect in /mcp.")
    required = COMMON_REQUIRED | (LITE_REQUIRED if product == "PRICING" else set())
    missing = required.difference(server["tools"])
    if missing:
        sys.exit("Missing tools: " + ", ".join(sorted(missing)) + ". Reconnect in /mcp.")
    if RETIRED.intersection(server["tools"]):
        sys.exit("Obsolete tools are still listed. Refresh the connection and check the server version.")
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
