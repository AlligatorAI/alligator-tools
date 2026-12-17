"""Read the current Codex inventory without starting a model turn."""
import json
import signal
import subprocess
import sys

REQUIRED = set("""get_current_account find_factories get_factory create_company_factory
get_factory_common_rules save_factory_common_rule get_factory_terms save_factory_terms
find_decoration_methods get_decoration_method prepare_decoration_source_upload
complete_decoration_source_upload get_decoration_source_page sync_decoration_method
find_supplier_profiles get_supplier_profile submit_supplier_identity save_supplier_profile
save_supplier_common_rule lookup_supplier_sku normalize_supplier_sku confirm_supplier_sku""".split())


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
    missing = REQUIRED.difference(server["tools"])
    if missing:
        sys.exit("Missing tools: " + ", ".join(sorted(missing)) + ". Reconnect in /mcp.")
    data = call(4, "mcpServer/tool/call", threadId=thread, server="alligator-crm",
                tool="get_current_account", arguments={})
    account = data.get("structuredContent") or json.loads(data["content"][0]["text"])
    if data.get("isError") or "crm:access" not in account["scopes"]:
        sys.exit(4)
    print("Verified required tools. Account %d, company %d." %
          (int(account["accountId"]), int(account["companyId"])))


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
