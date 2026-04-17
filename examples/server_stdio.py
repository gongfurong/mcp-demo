"""
MCP Server Example - stdio (Local) Mode

The AI client (e.g., OpenCode) automatically spawns this process
and communicates via stdin/stdout. No port required.

Usage:
    # Auto-managed by AI client (recommended):
    Configure in opencode.json with type: "local"

    # Manual testing with FastMCP Inspector:
    mcp dev examples/server_stdio.py
"""

from fastmcp import FastMCP
import datetime
import platform
import os

mcp = FastMCP("my-local-tools")


# ============ 工具 (Tools) ============
# AI 可以调用的函数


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
    """获取当前系统信息"""
    return {
        "os": platform.system(),
        "version": platform.version(),
        "machine": platform.machine(),
        "python": platform.python_version(),
        "user": os.getenv("USERNAME", "unknown"),
        "time": datetime.datetime.now().isoformat(),
    }


@mcp.tool()
def list_files(directory: str = ".") -> list[str]:
    """列出指定目录下的文件和文件夹"""
    try:
        entries = os.listdir(directory)
        return sorted(entries)
    except Exception as e:
        return [f"Error: {e}"]


@mcp.tool()
def read_text_file(path: str) -> str:
    """读取文本文件内容"""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error: {e}"


# ============ 资源 (Resources) ============
# AI 可以读取的只读数据


@mcp.resource("info://server")
def server_info() -> str:
    return "这是一个本地 MCP 示例服务器，提供计算和文件操作工具。"


@mcp.resource("info://version")
def version_info() -> str:
    return "1.0.0"


# ============ 提示模板 (Prompts) ============
# 预定义的提示词模板


@mcp.prompt()
def summarize_file(path: str) -> str:
    """生成一个总结文件内容的提示"""
    return f"请读取文件 {path} 的内容，然后用中文简要总结其主要内容。"


if __name__ == "__main__":
    mcp.run()  # 默认 stdio 模式
