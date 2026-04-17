# MCP (Model Context Protocol) 完整参考指南

> 整理时间：2026-04-17
> 基于实际开发实践和调研，涵盖协议原理、框架对比、开发实战、部署方案、Unity MCP 等内容。

---

## 目录

- [1. MCP 是什么](#1-mcp-是什么)
- [2. 核心架构](#2-核心架构)
- [3. 协议细节](#3-协议细节)
- [4. 开发框架对比](#4-开发框架对比)
- [5. 开发实战：从零构建 MCP Server](#5-开发实战从零构建-mcp-server)
- [6. 传输方式详解](#6-传输方式详解)
- [7. 客户端接入配置](#7-客户端接入配置)
- [8. 云托管与部署](#8-云托管与部署)
- [9. Unity MCP 专题](#9-unity-mcp-专题)
- [10. 安全与认证](#10-安全与认证)
- [11. 调试与排错](#11-调试与排错)
- [12. 最佳实践](#12-最佳实践)
- [13. 常见问题 FAQ](#13-常见问题-faq)
- [14. 资源链接汇总](#14-资源链接汇总)

---

## 1. MCP 是什么

### 1.1 定义

MCP（Model Context Protocol）是由 Anthropic 提出的开放协议标准，用于将 AI 大模型（LLM）与外部工具、数据源、服务进行标准化连接。可以理解为 **"AI 的 USB-C 接口"**——一个协议统一所有工具接入。

### 1.2 解决的问题

在 MCP 出现之前：
- 每个 AI 应用都需要为每个工具写独立的集成代码
- 没有标准化的工具描述格式
- 安全性、权限控制缺乏统一方案
- 工具复用困难，生态碎片化

MCP 之后：
- 工具开发一次，所有兼容客户端都能用
- 标准化的工具/资源/提示描述格式
- 内置安全审批和权限机制
- 生态统一，工具可复用可共享

### 1.3 核心概念

| 概念 | 说明 | 类比 |
|------|------|------|
| **Tool（工具）** | AI 可调用的函数，有输入输出 | API 接口 |
| **Resource（资源）** | 只读数据，AI 可查询 | 数据库视图 |
| **Prompt（提示模板）** | 预定义的提示词模板 | 函数模板 |
| **Server（服务端）** | 提供 Tool/Resource/Prompt 的程序 | 后端服务 |
| **Client（客户端）** | 调用 Server 的 AI 应用 | 前端应用 |
| **Host（宿主）** | 运行 Client 的环境 | 浏览器 |

---

## 2. 核心架构

### 2.1 整体架构

```
┌─────────────────────────────────────────────────┐
│  Host（宿主环境）                                  │
│  如 OpenCode、Claude Desktop、Cursor IDE          │
│                                                   │
│  ┌─────────────┐  ┌─────────────┐               │
│  │  MCP Client │  │  MCP Client │  ...          │
│  └──────┬──────┘  └──────┬──────┘               │
└─────────┼────────────────┼──────────────────────┘
          │ JSON-RPC 2.0   │ JSON-RPC 2.0
          ▼                ▼
   ┌──────────────┐ ┌──────────────┐
   │  MCP Server  │ │  MCP Server  │
   │  (Unity MCP) │ │ (自定义工具)  │
   └──────┬───────┘ └──────┬───────┘
          │                │
          ▼                ▼
   ┌──────────────┐ ┌──────────────┐
   │ Unity Editor │ │  数据库/API  │
   └──────────────┘ └──────────────┘
```

### 2.2 通信流程

```
1. Client → Server:  initialize（握手，协商能力）
2. Client → Server:  notifications/initialized（确认初始化）
3. Client → Server:  tools/list（获取工具列表）
4. Client → Server:  tools/call（调用某个工具）
5. Server → Client:  返回执行结果
```

### 2.3 协议版本

| 版本 | 时间 | 主要变化 |
|------|------|---------|
| 2024-11-05 | 2024.11 | 初始版本，SSE 传输 |
| 2025-03-26 | 2025.03 | Streamable HTTP，替代纯 SSE |
| 后续版本 | 持续更新 | OAuth 2.1、多租户等 |

---

## 3. 协议细节

### 3.1 JSON-RPC 2.0 消息格式

**请求：**
```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "add",
    "arguments": { "a": 42, "b": 58 }
  },
  "id": 1
}
```

**响应：**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "content": [
      { "type": "text", "text": "100.0" }
    ],
    "isError": false
  }
}
```

**通知（无 id，不需要响应）：**
```json
{
  "jsonrpc": "2.0",
  "method": "notifications/initialized"
}
```

### 3.2 工具定义格式（JSON Schema）

```json
{
  "name": "get_weather",
  "description": "获取指定城市的天气信息",
  "inputSchema": {
    "type": "object",
    "properties": {
      "city": {
        "type": "string",
        "description": "城市名称"
      }
    },
    "required": ["city"]
  }
}
```

### 3.3 主要方法一览

| 方法 | 方向 | 说明 |
|------|------|------|
| `initialize` | Client→Server | 握手，协商协议版本和能力 |
| `notifications/initialized` | Client→Server | 确认初始化完成 |
| `tools/list` | Client→Server | 获取所有工具列表 |
| `tools/call` | Client→Server | 调用指定工具 |
| `resources/list` | Client→Server | 获取资源列表 |
| `resources/read` | Client→Server | 读取资源内容 |
| `prompts/list` | Client→Server | 获取提示模板列表 |
| `prompts/get` | Client→Server | 获取指定提示模板 |
| `ping` | 双向 | 心跳检测 |

---

## 4. 开发框架对比

### 4.1 Python 框架

| 框架 | GitHub Stars | 许可证 | 特点 | 推荐度 |
|------|-------------|--------|------|--------|
| **FastMCP** | 24.6k | Apache 2.0 | 最主流，装饰器风格，功能最全，占 MCP 生态 70% | 首选 |
| **官方 Python SDK** | 官方维护 | MIT | 底层实现，FastMCP 的基础 | 需要精细控制时用 |
| **MCP Plexus** | 新兴 | 开源 | 多租户、OAuth 2.1、企业级安全 | 团队/生产环境 |
| **MCP Forge** | 新兴 | 开源 | CLI 脚手架，内置最佳实践模板 | 快速起步 |

### 4.2 TypeScript 框架

| 框架 | 特点 | 推荐度 |
|------|------|--------|
| **punkpeye/fastmcp** | TS 版 FastMCP，会话管理，CLI 模板 | TS 首选 |
| **LiteMCP** | 极简轻量，高吞吐 | 简单场景 |
| **mcp-framework** | CLI 驱动，自动 schema 生成 | 全功能应用 |
| **create-mcp-ts** | create-react-app 风格脚手架 | 零配置起步 |
| **官方 TS SDK** | 参考实现，Next.js 适配器 | 官方基线 |

### 4.3 其他语言

| 语言 | 框架 | 适用场景 |
|------|------|---------|
| C# | 官方 C# SDK | Unity、.NET 生态 |
| Go | 官方 Go SDK | 高性能微服务 |
| Rust | Rust MCP SDK | 极致性能 |
| Java | 官方 Java SDK | 企业 Java 生态 |
| C++ | oatpp-mcp | 嵌入式、游戏引擎 |

### 4.4 选型建议

```
个人开发 + Python → FastMCP（无脑选）
个人开发 + TypeScript → punkpeye/fastmcp
企业级 + 多租户 → MCP Plexus
游戏/Unity → C# SDK 或现有 Unity MCP 插件
极致性能 → Go / Rust SDK
```

---

## 5. 开发实战：从零构建 MCP Server

### 5.1 环境准备

```bash
# Python 3.10+
pip install fastmcp
```

### 5.2 模式一：stdio 本地服务器

文件：`server_stdio.py`

```python
from fastmcp import FastMCP
import os
import platform
import datetime

mcp = FastMCP("my-local-tools")

# ===== 工具定义 =====

@mcp.tool()
def add(a: float, b: float) -> float:
    """两数相加"""
    return a + b

@mcp.tool()
def system_info() -> dict:
    """获取系统信息"""
    return {
        "os": platform.system(),
        "version": platform.version(),
        "python": platform.python_version(),
        "time": datetime.datetime.now().isoformat(),
    }

@mcp.tool()
def list_files(directory: str = ".") -> list[str]:
    """列出目录文件"""
    try:
        return sorted(os.listdir(directory))
    except Exception as e:
        return [f"Error: {e}"]

@mcp.tool()
def read_text_file(path: str) -> str:
    """读取文本文件"""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error: {e}"

# ===== 资源定义 =====

@mcp.resource("info://server")
def server_info() -> str:
    return "本地 MCP 示例服务器"

@mcp.resource("info://version")
def version_info() -> str:
    return "1.0.0"

# ===== 提示模板 =====

@mcp.prompt()
def summarize_file(path: str) -> str:
    """生成总结文件的提示"""
    return f"请读取文件 {path}，用中文简要总结其主要内容。"

if __name__ == "__main__":
    mcp.run()  # 默认 stdio
```

**启动方式：** 不需要手动启动，OpenCode 会自动管理进程。

**配置：**
```json
{
  "mcp": {
    "my-local-tools": {
      "type": "local",
      "command": ["python", "C:/path/to/server_stdio.py"],
      "enabled": true
    }
  }
}
```

### 5.3 模式二：HTTP 局域网服务器

文件：`server_http.py`

```python
from fastmcp import FastMCP
import socket

mcp = FastMCP("my-lan-tools")

@mcp.tool()
def add(a: float, b: float) -> float:
    """两数相加"""
    return a + b

@mcp.tool()
def ping(message: str = "hello") -> str:
    """测试连通性"""
    return f"pong: {message} (from {socket.gethostname()})"

@mcp.tool()
def system_info() -> dict:
    """获取服务器系统信息"""
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    return {
        "hostname": hostname,
        "local_ip": local_ip,
    }

if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",   # 关键：监听所有网卡，局域网可访问
        port=9000,
    )
```

**启动方式：**
```bash
python server_http.py
# 输出: Uvicorn running on http://0.0.0.0:9000
```

**配置：**
```json
{
  "mcp": {
    "my-lan-tools": {
      "type": "remote",
      "url": "http://192.168.x.x:9000/mcp",
      "enabled": true
    }
  }
}
```

### 5.4 测试验证

```bash
# 方式一：FastMCP Inspector（开发推荐）
mcp dev server_stdio.py
# 浏览器打开 http://127.0.0.1:6274 可视化测试

# 方式二：Python 脚本测试 HTTP 服务
python -c "
import httpx
headers = {'Accept': 'application/json, text/event-stream'}
r = httpx.post('http://localhost:9000/mcp',
    json={
        'jsonrpc':'2.0',
        'method':'initialize',
        'params':{
            'protocolVersion':'2025-03-26',
            'capabilities':{},
            'clientInfo':{'name':'test','version':'1.0'}
        },
        'id':1
    },
    headers=headers)
print(r.status_code, r.text[:200])
"
```

### 5.5 高级功能

#### 带参数验证的工具
```python
from pydantic import BaseModel, Field

class SearchParams(BaseModel):
    query: str = Field(description="搜索关键词")
    limit: int = Field(default=10, ge=1, le=100, description="返回数量")

@mcp.tool()
def search(params: SearchParams) -> list[str]:
    """搜索内容"""
    # Pydantic 自动验证参数
    ...
```

#### 异步工具
```python
@mcp.tool()
async def fetch_url(url: str) -> str:
    """异步抓取 URL 内容"""
    async with httpx.AsyncClient() as client:
        resp = await client.get(url)
        return resp.text[:1000]
```

#### 带上下文的工具
```python
from fastmcp import Context

@mcp.tool()
async def long_task(ctx: Context, steps: int = 5) -> str:
    """带进度报告的长任务"""
    for i in range(steps):
        await ctx.report_progress(i, steps)
        await ctx.info(f"Step {i+1}/{steps}")
    return "Done"
```

#### 动态资源（带参数）
```python
@mcp.resource("file://{path}")
def read_file(path: str) -> str:
    """动态读取文件内容"""
    with open(path) as f:
        return f.read()
```

---

## 6. 传输方式详解

### 6.1 三种传输方式

| 传输方式 | 协议 | 适用场景 | OpenCode 配置 |
|---------|------|---------|--------------|
| **stdio** | stdin/stdout 管道 | 本地单客户端 | `type: "local"` |
| **SSE** (Server-Sent Events) | HTTP + EventStream | 远程/局域网（旧版） | `type: "remote"` |
| **Streamable HTTP** | HTTP POST + EventStream | 远程/局域网（推荐） | `type: "remote"` |

### 6.2 stdio 详解

```
OpenCode 进程 ←→ stdin/stdout ←→ MCP Server 进程
```

- OpenCode 启动时 fork 子进程运行 MCP Server
- 通过标准输入/输出传输 JSON-RPC 消息
- 进程生命周期由 OpenCode 管理
- 不占用网络端口
- 只支持单客户端

### 6.3 HTTP 详解

```
客户端 A ──HTTP POST──→ ┌────────────┐
客户端 B ──HTTP POST──→ │ MCP Server │ ←→ 业务逻辑
客户端 C ──HTTP POST──→ └────────────┘
                         0.0.0.0:9000
```

- 手动启动 Server 进程
- 支持多客户端同时连接
- 通过 `Mcp-Session-Id` 头区分会话
- 响应使用 SSE 格式（`text/event-stream`）
- `host="0.0.0.0"` → 局域网可访问
- `host="127.0.0.1"` → 仅本机

### 6.4 局域网配置要点

```python
# 服务端：监听所有网卡
mcp.run(transport="streamable-http", host="0.0.0.0", port=9000)
```

```
# 客户端配置（替换为服务器实际 IP）
url: "http://192.168.1.100:9000/mcp"
```

**注意事项：**
- Windows 防火墙需放行对应端口
- 确保客户端和服务端在同一网段
- 可用 `ipconfig` (Windows) / `ifconfig` (Mac/Linux) 查看本机 IP

---

## 7. 客户端接入配置

### 7.1 OpenCode

配置文件位置：`~/.config/opencode/opencode.json`

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    // stdio 本地模式
    "my-tools": {
      "type": "local",
      "command": ["python", "/path/to/server.py"],
      "enabled": true,
      "environment": {
        "MY_API_KEY": "xxx"    // 可传环境变量
      },
      "timeout": 5000          // 连接超时 ms
    },
    // HTTP 远程模式
    "remote-tools": {
      "type": "remote",
      "url": "http://localhost:9000/mcp",
      "enabled": true,
      "headers": {
        "Authorization": "Bearer xxx"  // 可选认证头
      }
    }
  }
}
```

**重要：修改配置后需重启 OpenCode 才能生效。MCP 工具只在启动时加载。**

### 7.2 Claude Desktop

配置文件：`~/.claude/mcp.json`

```json
{
  "mcpServers": {
    "my-tools": {
      "command": "python",
      "args": ["/path/to/server.py"]
    }
  }
}
```

### 7.3 Cursor IDE

配置文件：`~/.cursor/mcp.json`

```json
{
  "mcpServers": {
    "my-tools": {
      "command": "python",
      "args": ["/path/to/server.py"]
    }
  }
}
```

### 7.4 VS Code (Copilot)

在 `.vscode/settings.json` 中：

```json
{
  "mcp": {
    "servers": {
      "my-tools": {
        "command": "python",
        "args": ["/path/to/server.py"]
      }
    }
  }
}
```

---

## 8. 云托管与部署

### 8.1 免费方案对比

| 平台 | 免费额度 | 是否休眠 | 特点 |
|------|---------|---------|------|
| **Cloudflare Workers** | 10 万请求/天 | 不休眠 | 最慷慨，全球边缘节点，仅 JS/Wasm |
| **Vercel Hobby** | 100 万请求/月，100GB 带宽 | 无状态 | 适合 TS MCP |
| **Prefect Horizon** | 免费个人版 | 自动缩容 | MCP 专用，60 秒部署 |
| **Render** | 无限服务，512MB RAM | 15 分钟休眠 | 支持数据库 |
| **Fly.io** | 3 个 256MB VM | 不休眠 | 全球多区域 |
| **Railway** | $5 额度/月 | 按用量 | 灵活但额度少 |
| **Fastio** | 50GB 存储，5000 credits/月 | 不休眠 | MCP 专用，251 内置工具 |

### 8.2 自建部署方案

```bash
# Docker 部署
docker build -t my-mcp .
docker run -d -p 9000:9000 my-mcp

# systemd 服务（Linux）
sudo systemctl enable my-mcp
sudo systemctl start my-mcp

# PM2（Node.js）
pm2 start server.js --name my-mcp
```

### 8.3 Dockerfile 示例

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY server.py .
EXPOSE 9000
CMD ["python", "server.py"]
```

### 8.4 实际建议

```
个人开发 → 本地 stdio，不需要部署
团队内网 → HTTP 0.0.0.0 局域网模式
对外服务 → Cloudflare Workers 或 Vercel（免费够用）
企业生产 → 自建 Docker + Nginx 反向代理
```

---

## 9. Unity MCP 专题

### 9.1 三大 Unity MCP 实现对比

| | CoplayDev/unity-mcp | IvanMurzak/Unity-MCP | 官方 AI Assistant |
|--|---------------------|----------------------|-------------------|
| **GitHub** | [链接](https://github.com/CoplayDev/unity-mcp) | [链接](https://github.com/IvanMurzak/Unity-MCP) | [文档](https://docs.unity3d.com/Packages/com.unity.ai.assistant@2.0/manual/unity-mcp-overview.html) |
| **Stars** | 8.6k | 2.2k | N/A |
| **月下载量** | 低 | 19,408 (OpenUPM) | 无公开数据 |
| **Unity 版本** | 2021.3+ | 较宽 | Unity 6+ |
| **多项目支持** | 原生多实例 | 单项目(各自端口) | 单项目 |
| **底层框架** | FastMCP (Python) | 自研 | IPC (named pipes) |
| **工具数量** | 中等 | 100+ | 中等 |
| **传输方式** | HTTP | stdio/HTTP | IPC |
| **许可证** | MIT | Apache 2.0 | 商业 |
| **活跃度** | 一般 | 非常活跃 (131 releases) | 官方维护 |

### 9.2 Unity MCP 架构

```
AI 客户端 (OpenCode/Claude/Cursor)
    ↕ JSON-RPC (HTTP/stdio)
MCP Server (独立进程，如 Python/Node)
    ↕ SignalR / IPC / HTTP
Unity Editor Plugin (编辑器内运行)
    ↕ Unity API
Unity 场景/资源/脚本
```

### 9.3 关键行为特性

- **MCP 服务与 Unity 项目绑定**：Plugin 端运行在 Unity Editor 进程内，关闭 Unity 则 Plugin 失效
- **关闭 Unity 时 MCP 会断连**：即使 Server 进程还在，也无法与 Unity 通信
- **多项目需要多实例**：每个 Unity Editor 对应一个 MCP Plugin，通常需各自的 Server
- **端口隔离**：社区实现通常根据项目路径哈希分配端口（50000-59999）

### 9.4 实践记录

#### 通过 MCP 创建 Prefab 和场景实例

```
使用的工具链：
1. create_script       → 创建 C# 脚本
2. refresh_unity       → 等待编译
3. manage_gameobject   → 创建 Cube + 保存为 Prefab
4. manage_gameobject   → 实例化 Prefab 到场景
5. manage_components   → 设置组件属性（目标位置、速度、重力等）
6. manage_material     → 创建和赋值材质
7. manage_scene        → 保存场景
8. manage_editor       → Play/Stop 控制
9. execute_code        → 执行任意 C# 代码（创建 Prefab Variant 等复杂操作）
```

#### 常见问题

| 问题 | 原因 | 解决 |
|------|------|------|
| MCP 工具不出现 | 启动时 Server 没连上 | 确认服务运行后重启 OpenCode |
| save_as_prefab 多出模板对象 | 模板未自动删除 | 手动删除或用 execute_code |
| Rigidbody 重力未关闭 | Prefab 实例化后属性被覆盖 | 实例化后单独设置 |
| Prefab Variant 不是真变体 | 用了 new GameObject 而非 InstantiatePrefab | 必须从 PrefabUtility.InstantiatePrefab 创建 |

#### execute_code 注意事项

```csharp
// 用 UnityEngine.Object 而不是 Object（避免与 System.Object 歧义）
UnityEngine.Object.DestroyImmediate(go);

// 安全检查会阻止 DeleteAsset 等操作，需要 safety_checks=false
// AssetDatabase.DeleteAsset("Assets/xxx.prefab");

// execute_code 使用 CodeDom 编译器（C# 6），不支持高版本语法
// 如需 C# 12+，指定 compiler="roslyn"（需安装 Microsoft.CodeAnalysis）
```

#### batch_execute 优化

```
普通方式（3 次调用）:
  manage_components → CubeA
  manage_components → CubeB
  manage_components → CubeC

batch 方式（1 次调用）:
  batch_execute → [CubeA设置, CubeB设置, CubeC设置]

可以显著减少 token 消耗和延迟。
```

---

## 10. 安全与认证

### 10.1 传输层安全

| 层级 | 方案 |
|------|------|
| 本地 stdio | 无需加密，进程间通信 |
| 局域网 HTTP | 防火墙限制端口访问 |
| 公网 HTTP | 必须 HTTPS + 认证 |

### 10.2 认证方式

```jsonc
// API Key
{
  "type": "remote",
  "url": "https://my-mcp.example.com/mcp",
  "headers": {
    "Authorization": "Bearer {env:MY_API_KEY}"
  }
}

// OAuth 2.1（OpenCode 自动处理）
{
  "type": "remote",
  "url": "https://my-mcp.example.com/mcp",
  "oauth": {
    "clientId": "{env:CLIENT_ID}",
    "clientSecret": "{env:CLIENT_SECRET}",
    "scope": "tools:read tools:execute"
  }
}
```

### 10.3 服务端认证示例（FastMCP）

```python
from fastmcp import FastMCP
from fastmcp.server.auth import BearerTokenAuthProvider

auth = BearerTokenAuthProvider(token="my-secret-token")
mcp = FastMCP("secure-server", auth=auth)
```

### 10.4 安全最佳实践

- 不要在公网暴露无认证的 MCP 服务
- API Key 使用环境变量（`{env:KEY_NAME}`），不要硬编码
- 限制工具权限（如文件操作只允许特定目录）
- 生产环境使用 HTTPS
- 定期轮换凭据

---

## 11. 调试与排错

### 11.1 常用调试工具

```bash
# FastMCP Inspector（可视化 UI）
mcp dev server.py
# 打开 http://127.0.0.1:6274

# OpenCode MCP 状态检查
opencode mcp list

# 手动认证
opencode mcp auth my-server

# 调试连接
opencode mcp debug my-server
```

### 11.2 常见问题排查

| 症状 | 可能原因 | 排查方法 |
|------|---------|---------|
| 工具不出现 | Server 未启动/未连接 | `opencode mcp list` 检查状态 |
| 连接超时 | 端口不对/防火墙 | `netstat -ano \| findstr :端口` |
| 406 错误 | 缺少正确的 Accept 头 | 正常现象，直接 POST 不带 MCP 头会返回 406 |
| 工具调用失败 | 参数不匹配 | 检查 inputSchema 定义 |
| stdio 启动失败 | Python 路径/依赖问题 | 单独运行 `python server.py` 测试 |

### 11.3 日志调试

```python
import logging
logging.basicConfig(level=logging.DEBUG)

mcp = FastMCP("debug-server")

@mcp.tool()
def my_tool(x: int) -> int:
    logging.info(f"my_tool called with x={x}")
    return x * 2
```

---

## 12. 最佳实践

### 12.1 工具设计原则

```
1. 单一职责：每个工具做一件事
   好：add(a, b)、multiply(a, b)
   差：calculate(a, b, operation)

2. 清晰的描述：AI 靠描述选择工具
   好："""获取指定城市的实时天气，返回温度和天气状况"""
   差："""天气"""

3. 明确的参数类型和约束
   好：limit: int = Field(ge=1, le=100, description="返回数量上限")
   差：limit = 10

4. 优雅的错误处理：返回错误信息而非抛异常
   好：return {"error": "城市不存在", "city": city}
   差：raise ValueError("城市不存在")

5. 幂等性：相同参数多次调用结果一致（尤其是写操作要注意）
```

### 12.2 性能优化

```
1. 用 batch_execute 合并多个独立操作
2. 资源用 Resource 而非 Tool（Resource 可缓存）
3. 大数据分页返回，不要一次返回全部
4. 异步工具用 async def，避免阻塞
5. stdio 模式比 HTTP 省开销（少了网络层）
```

### 12.3 Token 节省技巧

```
1. 工具数量控制在需要的范围内（每个工具定义占 token）
2. 描述简洁但准确（不要写小说）
3. 返回值精简（不要返回巨大 JSON）
4. 可以用 OpenCode 的 tools 配置禁用不需要的工具组
   "tools": { "my-mcp_unused*": false }
```

---

## 13. 常见问题 FAQ

### Q: MCP 和 API 有什么区别？
A: MCP 是 API 之上的标准化协议层。普通 API 需要 AI 知道具体的 URL、参数格式；MCP 通过标准化的工具描述让 AI 自动发现和调用工具。

### Q: 一个 MCP Server 可以提供多少工具？
A: 技术上无限制，但实际建议控制在 10-50 个。过多工具会增加 token 消耗（每个工具的 schema 都会注入到 AI 上下文中）。

### Q: 多个 MCP Server 之间能通信吗？
A: 不能直接通信。MCP Server 之间是隔离的，它们各自与 Client 通信。如果需要跨 Server 协调，由 AI Client（Host）层面串联。

### Q: 修改了 MCP 工具后要重启吗？
A: stdio 模式下 OpenCode 会重启进程；HTTP 模式下服务端改代码需重启进程。客户端（OpenCode）通常需要重启才能刷新工具列表。

### Q: MCP 可以在移动端使用吗？
A: MCP 本身是协议，与平台无关。只要有支持 MCP 的客户端就行。目前主要在桌面端（OpenCode、Claude、Cursor），移动端尚无主流客户端。

### Q: FastMCP 的 "Deploy free" 是什么？
A: 是 Prefect Horizon 平台的推广信息，在 FastMCP 启动时自动显示。它是一个可选的云托管服务，不用理会。本地开发完全免费，无需任何云服务。

### Q: MCP 会泄露我的数据吗？
A: MCP 通信默认在本地（stdio）或本地网络（HTTP）。不会主动上传数据到任何云端。但如果你连接远程 MCP 服务，数据会经过网络传输，需确保用 HTTPS。

---

## 14. 资源链接汇总

### 官方

| 资源 | 链接 |
|------|------|
| MCP 协议官网 | https://modelcontextprotocol.io |
| MCP 协议规范 | https://spec.modelcontextprotocol.io |
| Python SDK | https://github.com/modelcontextprotocol/python-sdk |
| TypeScript SDK | https://github.com/modelcontextprotocol/typescript-sdk |
| 官方 Server 合集 | https://github.com/modelcontextprotocol/servers |

### 框架

| 资源 | 链接 |
|------|------|
| FastMCP (Python) | https://gofastmcp.com |
| FastMCP GitHub | https://github.com/prefecthq/fastmcp |
| FastMCP TS 版 | https://github.com/punkpeye/fastmcp |

### Unity MCP

| 资源 | 链接 |
|------|------|
| CoplayDev/unity-mcp | https://github.com/CoplayDev/unity-mcp |
| IvanMurzak/Unity-MCP | https://github.com/IvanMurzak/Unity-MCP |
| IvanMurzak Wiki | https://github.com/IvanMurzak/Unity-MCP/wiki |
| 官方 AI Assistant | https://docs.unity3d.com/Packages/com.unity.ai.assistant@2.0/manual/unity-mcp-overview.html |

### 云托管

| 资源 | 链接 |
|------|------|
| Prefect Horizon | https://horizon.prefect.io |
| Cloudflare Workers | https://workers.cloudflare.com |
| Vercel | https://vercel.com |
| Render | https://render.com |

### 学习资源

| 资源 | 链接 |
|------|------|
| 微软 MCP 入门 | https://github.com/microsoft/mcp-for-beginners |
| Awesome MCP Servers | https://github.com/wong2/awesome-mcp-servers |
| OpenCode MCP 配置文档 | https://opencode.ai/docs/mcp-servers/ |

### AI 客户端

| 客户端 | MCP 配置位置 |
|--------|-------------|
| OpenCode | `~/.config/opencode/opencode.json` → `mcp` 字段 |
| Claude Desktop | `~/.claude/mcp.json` |
| Cursor | `~/.cursor/mcp.json` |
| VS Code Copilot | `.vscode/settings.json` → `mcp` 字段 |

---

> 本文档基于 2026 年 4 月的信息整理，MCP 生态发展迅速，建议定期查阅官方文档获取最新信息。
