# backend/tests/test_userflow_mcp.py
"""Automated tests that exercise the MCP user flow (stdio server).

These tests start the stdio-only MCP server (same command Claude uses) and send
JSON-RPC messages over stdin/stdout to exercise discovery, tools and resources.

Run locally from the repo root (recommended):

python backend/tests/test_userflow_mcp.py

Or with pytest:

pytest -q backend/tests/test_userflow_mcp.py
"""

import subprocess
import json
import time
from pathlib import Path


def _venv_python():
    backend_dir = Path(__file__).parent.parent
    venv_python = backend_dir / ".venv" / "Scripts" / "python.exe"
    if venv_python.exists():
        return str(venv_python), str(backend_dir.parent)
    # fallback
    return "python", str(backend_dir.parent)


def _run_messages_and_collect(cmd, messages, cwd, timeout=10):
    """Start process, send messages, return (stdout, stderr, returncode).

    This approach sends messages and reads stdout/stderr in background threads.
    It waits until any expected response id (from the outgoing messages) is
    observed in the server output or until `timeout` seconds elapse. This
    avoids a fixed sleep and is less timing-sensitive.
    """
    import threading

    process = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        cwd=cwd,
    )

    # send the messages
    for msg in messages:
        process.stdin.write(json.dumps(msg) + "\n")
    process.stdin.flush()

    # derive expected response ids from outgoing messages (skip initialize id=0)
    expected_ids = set()
    for msg in messages:
        mid = msg.get("id")
        if mid and msg.get("method") != "initialize":
            expected_ids.add(mid)

    stdout_lines = []
    stderr_lines = []

    def _reader(stream, collector):
        try:
            for line in stream:
                collector.append(line.rstrip("\n"))
        except Exception:
            pass

    t_out = threading.Thread(
        target=_reader, args=(process.stdout, stdout_lines), daemon=True
    )
    t_err = threading.Thread(
        target=_reader, args=(process.stderr, stderr_lines), daemon=True
    )
    t_out.start()
    t_err.start()

    # Wait until we see expected responses or timeout
    deadline = time.time() + timeout
    seen_expected = False
    while time.time() < deadline:
        # scan collected stdout for JSON responses with expected ids
        for line in list(stdout_lines):
            try:
                obj = json.loads(line)
            except Exception:
                continue
            if obj.get("id") in expected_ids and ("result" in obj or "error" in obj):
                seen_expected = True
                break
        if seen_expected:
            break
        # small sleep to avoid busy loop
        time.sleep(0.05)

    # signal EOF to the server so it can exit cleanly
    try:
        process.stdin.close()
    except Exception:
        pass

    # give the process a short grace period to finish writing remaining output
    try:
        process.wait(timeout=2)
    except Exception:
        try:
            process.kill()
        except Exception:
            pass

    # ensure reader threads are finished
    t_out.join(timeout=1)
    t_err.join(timeout=1)

    stdout = "\n".join(stdout_lines)
    stderr = "\n".join(stderr_lines)
    return stdout, stderr, process.returncode


def test_discovery_lists_tools_and_resources():
    cmd, cwd = _venv_python()
    cmd = [cmd, "-m", "backend.mcp.mcp_stdio_server"]

    # This test is being removed as per the patch request

    initialize = {
        "jsonrpc": "2.0",
        "id": 0,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "test-client", "version": "1.0.0"},
        },
    }
    initialized = {
        "jsonrpc": "2.0",
        "method": "notifications/initialized",
        "params": {},
        # This test is being replaced with a new test for customer id 1
    }
    tools_msg = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
    resources_msg = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "resources/list",
        "params": {},
    }

    stdout, stderr, rc = _run_messages_and_collect(
        cmd, [initialize, initialized, tools_msg, resources_msg], cwd
    )

    assert stdout, f"No stdout from server. STDERR:\n{stderr}"

    # check tools list present
    found_tools = any(
        "get_customer_tool" in line
        or "search_customers_tool" in line
        or "list_orders_for_customer_tool" in line
        for line in stdout.splitlines()
    )
    assert found_tools, f"Tools not listed in stdout. Got:\n{stdout}\nERR:\n{stderr}"

    # check resources list present
    found_resources = any(
        "res://customer" in line or "resources" in line for line in stdout.splitlines()
    )
    assert (
        found_resources
    ), f"Resources not listed in stdout. Got:\n{stdout}\nERR:\n{stderr}"


def test_get_customer_by_id_returns_customer_shape():
    cmd, cwd = _venv_python()
    cmd = [cmd, "-m", "backend.mcp.mcp_stdio_server"]

    # replace 1 with an id that exists in your local DB if needed
    get_customer = {
        "jsonrpc": "2.0",
        "id": 10,
        "method": "tools/call",
        "params": {"name": "get_customer_tool", "arguments": {"customer_id": 1}},
    }

    initialize = {
        "jsonrpc": "2.0",
        "id": 0,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "test-client", "version": "1.0.0"},
        },
    }
    # Send the initialized notification before making any tool calls
    initialized = {
        "jsonrpc": "2.0",
        "method": "notifications/initialized",
        "params": {},
    }

    stdout, stderr, rc = _run_messages_and_collect(
        cmd, [initialize, initialized, get_customer], cwd
    )

    assert stdout, f"No stdout from server. STDERR:\n{stderr}"

    # search for a JSON response containing expected customer fields
    ok = False
    for line in stdout.splitlines():
        try:
            obj = json.loads(line)
        except Exception:
            continue
        # result for id 10 should contain a Customer or an error
        if obj.get("id") == 10 and "result" in obj:
            res = obj["result"]
            # result may contain 'id' or 'customer' nested; be permissive
            text = json.dumps(res)
            if "id" in text and "name" in text and "email" in text:
                ok = True
    assert (
        ok
    ), f"Did not find expected customer response in stdout. STDOUT:\n{stdout}\nSTDERR:\n{stderr}"


def test_search_customers_returns_list():
    cmd, cwd = _venv_python()
    cmd = [cmd, "-m", "backend.mcp.mcp_stdio_server"]

    search = {
        "jsonrpc": "2.0",
        "id": 20,
        "method": "tools/call",
        "params": {
            "name": "search_customers_tool",
            "arguments": {"q": "Alice", "limit": 10},
        },
    }

    initialize = {
        "jsonrpc": "2.0",
        "id": 0,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "test-client", "version": "1.0.0"},
        },
    }
    initialized = {
        "jsonrpc": "2.0",
        "method": "notifications/initialized",
        "params": {},
    }

    stdout, stderr, rc = _run_messages_and_collect(
        cmd, [initialize, initialized, search], cwd
    )

    assert stdout, f"No stdout from server. STDERR:\n{stderr}"

    found = False
    for line in stdout.splitlines():
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if obj.get("id") == 20 and "result" in obj:
            # accept multiple result shapes returned by the MCP tool
            res = obj["result"]
            # shape A: direct list
            if isinstance(res, list) and len(res) > 0:
                found = True
            # shape B: structuredContent.result
            elif isinstance(res, dict):
                sc = res.get("structuredContent")
                if isinstance(sc, dict):
                    inner = sc.get("result")
                    if isinstance(inner, list) and len(inner) > 0:
                        found = True
                # shape C: content may contain JSON text
                content = res.get("content")
                if isinstance(content, list) and len(content) > 0:
                    for item in content:
                        if isinstance(item, dict):
                            txt = item.get("text")
                            if not txt:
                                continue
                            try:
                                parsed = json.loads(txt)
                            except Exception:
                                continue
                            if isinstance(parsed, list) and len(parsed) > 0:
                                found = True
                                break
                            if isinstance(parsed, dict):
                                # single object counts as a result
                                found = True
                                break
    assert (
        found
    ), f"search_customers_tool response not found. STDOUT:\n{stdout}\nSTDERR:\n{stderr}"


def test_list_orders_for_customer_returns_orders():
    cmd, cwd = _venv_python()
    cmd = [cmd, "-m", "backend.mcp.mcp_stdio_server"]

    list_orders = {
        "jsonrpc": "2.0",
        "id": 30,
        "method": "tools/call",
        "params": {
            "name": "list_orders_for_customer_tool",
            "arguments": {"customer_id": 1, "limit": 5},
        },
    }

    initialize = {
        "jsonrpc": "2.0",
        "id": 0,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "test-client", "version": "1.0.0"},
        },
    }
    initialized = {
        "jsonrpc": "2.0",
        "method": "notifications/initialized",
        "params": {},
    }

    stdout, stderr, rc = _run_messages_and_collect(
        cmd, [initialize, initialized, list_orders], cwd
    )

    assert stdout, f"No stdout from server. STDERR:\n{stderr}"

    found = False
    for line in stdout.splitlines():
        try:
            obj = json.loads(line)
        except Exception:
            continue
        if obj.get("id") == 30 and "result" in obj:
            res = obj["result"]
            # expect a list of orders or a non-empty result
            if (isinstance(res, list) and len(res) > 0) or (
                isinstance(res, dict) and res
            ):
                found = True
    assert (
        found
    ), f"list_orders_for_customer_tool response not found. STDOUT:\n{stdout}\nSTDERR:\n{stderr}"
