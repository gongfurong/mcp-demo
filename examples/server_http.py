"""
MCP Server Example - HTTP (LAN) Mode

Listens on all network interfaces, allowing any device on the
local network to connect. Supports multiple concurrent clients.

Usage:
    python examples/server_http.py
    # Server starts at http://0.0.0.0:9000

    # Then configure AI client with:
    #   url: "http://YOUR_IP:9000/mcp"

Environment variables (optional):
    MCP_HOST  - Bind address (default: 0.0.0.0)
    MCP_PORT  - Port number (default: 9000)
"""

from fastmcp import FastMCP
import datetime
import platform
import os
import socket

mcp = FastMCP("my-lan-tools")


# ============ 工具 (Tools) ============


@mcp.tool()
def add(a: float, b: float) -> float:
    """两数相加"""
    return a + b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """两数相乘"""
    return a * b


@mcp.tool()
def system_info() -> dict:
    """获取服务器的系统信息"""
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    return {
        "hostname": hostname,
        "local_ip": local_ip,
        "os": platform.system(),
        "version": platform.version(),
        "python": platform.python_version(),
        "time": datetime.datetime.now().isoformat(),
    }


@mcp.tool()
def list_files(directory: str = ".") -> list[str]:
    """列出服务器上指定目录的文件"""
    try:
        entries = os.listdir(directory)
        return sorted(entries)
    except Exception as e:
        return [f"Error: {e}"]


@mcp.tool()
def ping(message: str = "hello") -> str:
    """测试连通性"""
    return f"pong: {message} (from {socket.gethostname()})"


# ============ 资源 (Resources) ============


@mcp.resource("info://server")
def server_info() -> str:
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    return f"局域网 MCP 服务器 | 主机: {hostname} | IP: {local_ip}"


if __name__ == "__main__":
    # host="0.0.0.0" listens on all interfaces (LAN accessible)
    # host="127.0.0.1" would restrict to localhost only
    host = os.getenv("MCP_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_PORT", "9000"))

    mcp.run(
        transport="streamable-http",
        host=host,
        port=port,
    )
