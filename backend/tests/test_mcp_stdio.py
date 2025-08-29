# backend/tests/test_mcp_stdio.py
import subprocess
import json
import sys
import os
from pathlib import Path


def test_mcp_stdio():
    """Test MCP server via stdio transport (same as Claude uses)"""

    # Get the path to the MCP server script
    backend_dir = Path(__file__).parent.parent
    venv_python = backend_dir / ".venv" / "Scripts" / "python.exe"

    if not venv_python.exists():
        print(f"Virtual environment python not found at {venv_python}")
        # Fallback to system python
        venv_python = "python"

    # Start the MCP server process (using new stdio-only server)
    cmd = [str(venv_python), "-m", "backend.mcp.mcp_stdio_server"]
    print(f"Starting MCP server: {' '.join(cmd)}")

    try:
        # Start process with stdio pipes
        process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=str(backend_dir.parent),  # Run from repo root
        )

        # Send initialize message (same as Claude sends)
        initialize_msg = {
            "jsonrpc": "2.0",
            "id": 0,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "test-client", "version": "1.0.0"},
            },
        }

        print("Sending initialize message...")
        print(f"Message: {json.dumps(initialize_msg)}")

        # Send the message
        process.stdin.write(json.dumps(initialize_msg) + "\n")
        process.stdin.flush()

        # Wait for response (with timeout)
        try:
            stdout, stderr = process.communicate(timeout=10)

            print(f"Process exit code: {process.returncode}")
            print(f"STDOUT:\n{stdout}")
            print(f"STDERR:\n{stderr}")

            if stdout:
                try:
                    response = json.loads(stdout.strip())
                    print(f"Parsed response: {json.dumps(response, indent=2)}")
                except json.JSONDecodeError as e:
                    print(f"Failed to parse JSON response: {e}")

        except subprocess.TimeoutExpired:
            print("Process timed out!")
            process.kill()
            stdout, stderr = process.communicate()
            print(f"STDOUT after timeout:\n{stdout}")
            print(f"STDERR after timeout:\n{stderr}")

    except Exception as e:
        print(f"Error running MCP server: {e}")
        return False

    return process.returncode == 0


def test_mcp_list_tools():
    """Test listing tools via stdio"""

    backend_dir = Path(__file__).parent.parent
    venv_python = backend_dir / ".venv" / "Scripts" / "python.exe"

    if not venv_python.exists():
        venv_python = "python"

    cmd = [str(venv_python), "-m", "backend.mcp.mcp_stdio_server"]

    try:
        process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=str(backend_dir.parent),
        )

        # Send initialize first
        initialize_msg = {
            "jsonrpc": "2.0",
            "id": 0,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "test-client", "version": "1.0.0"},
            },
        }

        # Send initialized notification (required after initialize response)
        initialized_msg = {
            "jsonrpc": "2.0",
            "method": "notifications/initialized",
            "params": {},
        }

        # Send tools/list request
        tools_msg = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}

        print("Sending initialize + initialized + tools/list messages...")

        # Send all messages in sequence
        process.stdin.write(json.dumps(initialize_msg) + "\n")
        process.stdin.write(json.dumps(initialized_msg) + "\n")
        process.stdin.write(json.dumps(tools_msg) + "\n")
        process.stdin.flush()

        # Read responses
        stdout, stderr = process.communicate(timeout=10)

        print(f"Process exit code: {process.returncode}")
        print(f"STDOUT:\n{stdout}")
        print(f"STDERR:\n{stderr}")

        # Parse multi-line JSON responses
        if stdout:
            for line in stdout.strip().split("\n"):
                if line.strip():
                    try:
                        response = json.loads(line)
                        print(f"Response: {json.dumps(response, indent=2)}")
                    except json.JSONDecodeError as e:
                        print(f"Failed to parse line: {line} - {e}")

    except subprocess.TimeoutExpired:
        print("Process timed out!")
        process.kill()
    except Exception as e:
        print(f"Error: {e}")


def main():
    print("=== Testing MCP Server via stdio ===")
    print()

    print("Test 1: Initialize handshake")
    test_mcp_stdio()
    print()

    print("Test 2: List tools")
    test_mcp_list_tools()


if __name__ == "__main__":
    main()
