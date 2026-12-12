import json
import sys

for line in sys.stdin:
    try:
        message = json.loads(line)
    except ValueError:
        continue
    method = message.get("method")
    if method == "tools/list":
        result = {"tools": [{"name": "proxy.http_history", "description": "Read proxy history"}]}
    elif method == "tools/call":
        result = {"content": [{"type": "text", "text": "mcp-ok"}]}
    else:
        result = {}
    print(json.dumps({"jsonrpc": "2.0", "id": message.get("id", 1), "result": result}), flush=True)
