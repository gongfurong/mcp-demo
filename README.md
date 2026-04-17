# MCP Demo

> Practical examples and comprehensive guide for building MCP (Model Context Protocol) servers.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-green.svg)](https://www.python.org/)
[![FastMCP](https://img.shields.io/badge/FastMCP-3.2%2B-purple.svg)](https://gofastmcp.com)

[English](README.md) | [中文](README.zh-CN.md)

## What is MCP?

MCP (Model Context Protocol) is an open standard by Anthropic for connecting AI models (LLMs) to external tools, data sources, and services. Think of it as **"USB-C for AI"** — one protocol to connect everything.

```
AI Client (OpenCode / Claude / Cursor)
    ↕  JSON-RPC 2.0
MCP Server (your code)
    ↕
External Systems (APIs / databases / Unity / anything)
```

## Features

This repository provides:

- **Two ready-to-run MCP server examples** (stdio + HTTP)
- **OpenCode configuration templates**
- **Comprehensive MCP reference guide** (500+ lines, Chinese)
- Covers: protocol details, framework comparison, security, debugging, Unity MCP, deployment, and more

## Quick Start

### Prerequisites

- Python 3.10+
- pip

### Install

```bash
git clone https://github.com/YOUR_USERNAME/mcp-demo.git
cd mcp-demo
pip install -r requirements.txt
```

### Example 1: Local stdio Server

The stdio server communicates via stdin/stdout. The AI client (e.g., OpenCode) manages the process lifecycle automatically.

```bash
# Test with FastMCP Inspector
mcp dev examples/server_stdio.py
# Opens http://127.0.0.1:6274 for visual testing
```

**OpenCode configuration** (`~/.config/opencode/opencode.json`):

```json
{
  "mcp": {
    "my-local-tools": {
      "type": "local",
      "command": ["python", "/path/to/mcp-demo/examples/server_stdio.py"],
      "enabled": true
    }
  }
}
```

### Example 2: HTTP LAN Server

The HTTP server listens on all interfaces, allowing any device on the local network to connect.

```bash
python examples/server_http.py
# Server starts at http://0.0.0.0:9000
```

**OpenCode configuration:**

```json
{
  "mcp": {
    "my-lan-tools": {
      "type": "remote",
      "url": "http://YOUR_SERVER_IP:9000/mcp",
      "enabled": true
    }
  }
}
```

## Available Tools

Both servers provide these MCP tools:

| Tool | Description |
|------|-------------|
| `add(a, b)` | Add two numbers |
| `multiply(a, b)` | Multiply two numbers |
| `system_info()` | Get system/server information |
| `list_files(directory)` | List files in a directory |
| `ping(message)` | Test connectivity (HTTP only) |
| `read_text_file(path)` | Read a text file (stdio only) |

## Transport Modes

| Mode | Protocol | Use Case | Config Type |
|------|----------|----------|-------------|
| **stdio** | stdin/stdout | Single user, local | `type: "local"` |
| **HTTP** | Streamable HTTP | Multi-user, LAN/remote | `type: "remote"` |

**Key difference for LAN access:**
- `host="0.0.0.0"` — listens on all interfaces (LAN accessible)
- `host="127.0.0.1"` — localhost only

## Project Structure

```
mcp-demo/
├── README.md                  # English documentation
├── README.zh-CN.md            # Chinese documentation
├── LICENSE                    # MIT License
├── CHANGELOG.md               # Version history
├── CONTRIBUTING.md            # Contribution guide
├── requirements.txt           # Python dependencies
├── .gitignore
├── examples/
│   ├── server_stdio.py        # stdio mode example
│   ├── server_http.py         # HTTP mode example
│   └── opencode.jsonc         # OpenCode config examples
└── docs/
    └── MCP-Guide.md           # Comprehensive MCP reference (Chinese)
```

## Documentation

See [docs/MCP-Guide.md](docs/MCP-Guide.md) for a comprehensive reference covering:

- MCP protocol internals (JSON-RPC 2.0, schemas, methods)
- Framework comparison (FastMCP, official SDKs, LiteMCP, etc.)
- Development tutorial with advanced features (async, context, validation)
- Transport deep dive (stdio vs SSE vs Streamable HTTP)
- Client configuration (OpenCode, Claude, Cursor, VS Code)
- Free cloud hosting options (Cloudflare Workers, Vercel, Render, etc.)
- Unity MCP guide (CoplayDev, IvanMurzak, official AI Assistant)
- Security and authentication (API keys, OAuth 2.1)
- Debugging and troubleshooting
- Best practices and FAQ

## Compatible Clients

| Client | Config Location |
|--------|----------------|
| [OpenCode](https://opencode.ai) | `~/.config/opencode/opencode.json` |
| [Claude Desktop](https://claude.ai) | `~/.claude/mcp.json` |
| [Cursor](https://cursor.sh) | `~/.cursor/mcp.json` |
| [VS Code Copilot](https://code.visualstudio.com) | `.vscode/settings.json` |

## Related Links

| Resource | URL |
|----------|-----|
| MCP Specification | https://modelcontextprotocol.io |
| FastMCP Framework | https://gofastmcp.com |
| FastMCP GitHub | https://github.com/prefecthq/fastmcp |
| Python SDK | https://github.com/modelcontextprotocol/python-sdk |
| TypeScript SDK | https://github.com/modelcontextprotocol/typescript-sdk |
| Awesome MCP Servers | https://github.com/wong2/awesome-mcp-servers |

## License

[MIT](LICENSE)
