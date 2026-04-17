# MCP Demo

> MCP（Model Context Protocol）服务器实战示例与完整参考指南。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-green.svg)](https://www.python.org/)
[![FastMCP](https://img.shields.io/badge/FastMCP-3.2%2B-purple.svg)](https://gofastmcp.com)

[English](README.md) | [中文](README.zh-CN.md)

## MCP 是什么？

MCP（Model Context Protocol）是 Anthropic 提出的开放协议，用于将 AI 大模型与外部工具、数据源、服务进行标准化连接。可以理解为 **"AI 的 USB-C"** — 一个协议统一所有工具接入。

```
AI 客户端 (OpenCode / Claude / Cursor)
    ↕  JSON-RPC 2.0
MCP 服务器 (你的代码)
    ↕
外部系统 (API / 数据库 / Unity / 任何东西)
```

## 本仓库提供

- **两个可直接运行的 MCP 服务器示例**（stdio 本地 + HTTP 局域网）
- **OpenCode 配置模板**
- **完整的 MCP 参考指南**（500+ 行中文文档）
- 覆盖：协议细节、框架对比、安全认证、调试排错、Unity MCP、部署方案等

## 快速开始

### 环境要求

- Python 3.10+
- pip

### 安装

```bash
git clone https://github.com/YOUR_USERNAME/mcp-demo.git
cd mcp-demo
pip install -r requirements.txt
```

### 示例一：stdio 本地服务器

通过 stdin/stdout 通信，AI 客户端自动管理进程。

```bash
# 使用 FastMCP Inspector 测试
mcp dev examples/server_stdio.py
# 打开 http://127.0.0.1:6274 可视化测试
```

**OpenCode 配置**（`~/.config/opencode/opencode.json`）：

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

### 示例二：HTTP 局域网服务器

监听所有网卡，局域网内任何设备可连接。

```bash
python examples/server_http.py
# 服务启动在 http://0.0.0.0:9000
```

**OpenCode 配置：**

```json
{
  "mcp": {
    "my-lan-tools": {
      "type": "remote",
      "url": "http://你的服务器IP:9000/mcp",
      "enabled": true
    }
  }
}
```

## 提供的工具

| 工具 | 说明 |
|------|------|
| `add(a, b)` | 两数相加 |
| `multiply(a, b)` | 两数相乘 |
| `system_info()` | 获取系统信息 |
| `list_files(directory)` | 列出目录文件 |
| `ping(message)` | 测试连通性（仅 HTTP） |
| `read_text_file(path)` | 读取文本文件（仅 stdio） |

## 传输模式对比

| 模式 | 协议 | 适用场景 | 配置类型 |
|------|------|---------|---------|
| **stdio** | stdin/stdout | 单人本地使用 | `type: "local"` |
| **HTTP** | Streamable HTTP | 多人/局域网/远程 | `type: "remote"` |

**局域网关键点：**
- `host="0.0.0.0"` — 监听所有网卡（局域网可访问）
- `host="127.0.0.1"` — 仅本机

## 项目结构

```
mcp-demo/
├── README.md                  # 英文文档
├── README.zh-CN.md            # 中文文档
├── LICENSE                    # MIT 许可证
├── CHANGELOG.md               # 变更日志
├── CONTRIBUTING.md            # 贡献指南
├── requirements.txt           # Python 依赖
├── .gitignore
├── examples/
│   ├── server_stdio.py        # stdio 模式示例
│   ├── server_http.py         # HTTP 模式示例
│   └── opencode.jsonc         # OpenCode 配置示例
└── docs/
    └── MCP-Guide.md           # 完整 MCP 参考指南（中文）
```

## 详细文档

查看 [docs/MCP-Guide.md](docs/MCP-Guide.md) 获取完整参考，内容包括：

- MCP 协议内部机制（JSON-RPC 2.0、Schema、方法列表）
- 开发框架对比（FastMCP、官方 SDK、LiteMCP 等）
- 开发教程与高级功能（异步、上下文、参数验证）
- 传输方式深度解析（stdio / SSE / Streamable HTTP）
- 客户端配置（OpenCode、Claude、Cursor、VS Code）
- 免费云托管方案（Cloudflare Workers、Vercel、Render 等）
- Unity MCP 指南（CoplayDev、IvanMurzak、官方 AI Assistant）
- 安全与认证（API Key、OAuth 2.1）
- 调试与排错
- 最佳实践与 FAQ

## 兼容的 AI 客户端

| 客户端 | 配置位置 |
|--------|---------|
| [OpenCode](https://opencode.ai) | `~/.config/opencode/opencode.json` |
| [Claude Desktop](https://claude.ai) | `~/.claude/mcp.json` |
| [Cursor](https://cursor.sh) | `~/.cursor/mcp.json` |
| [VS Code Copilot](https://code.visualstudio.com) | `.vscode/settings.json` |

## 相关链接

| 资源 | 链接 |
|------|------|
| MCP 协议官网 | https://modelcontextprotocol.io |
| FastMCP 框架 | https://gofastmcp.com |
| FastMCP GitHub | https://github.com/prefecthq/fastmcp |
| Python SDK | https://github.com/modelcontextprotocol/python-sdk |
| TypeScript SDK | https://github.com/modelcontextprotocol/typescript-sdk |
| Awesome MCP Servers | https://github.com/wong2/awesome-mcp-servers |

## 许可证

[MIT](LICENSE)
