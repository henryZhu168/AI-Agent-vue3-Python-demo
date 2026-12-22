# AI Agent Demo

一个前后端分离的 AI Agent 对话示例项目，包含：

- `python-project`：基于 FastAPI + OpenAI 兼容接口的 Agent 服务，提供 Function Calling、SSE 流式对话、工具调用（数学计算、天气查询）能力。
- `vue-project`：基于 Vue 3 + Vite 的 AI 在线聊天前端，对接后端 SSE 流式接口，支持 Markdown 渲染、代码高亮、上下文记忆等。

## 功能特性

- **流式对话**：后端通过 SSE（Server-Sent Events）逐字返回模型输出，前端实时打字机效果展示。
- **Function Calling 工具调用**：
  - `calculate`：安全计算数学表达式（仅允许数字与运算符）。
  - `get_weather`：查询指定城市当天 / 明天 / 后天的天气（数据来源于 Open-Meteo 免费接口）。
- **多轮上下文记忆**：前端可开关上下文记忆，开启时携带最近 12 条已完成对话。
- **Markdown 与代码高亮**：AI 回复支持 Markdown 渲染、代码块语法高亮，并使用 DOMPurify 做 XSS 净化。
- **交互控制**：支持停止生成、清空对话、Enter 发送 / Shift + Enter 换行、自动滚动到底部。
- **接口文档**：FastAPI 自动生成 Swagger / ReDoc 文档。
- **后续规划**：加入知识库匹配（RAG）。

## 技术栈

### 后端（python-project）

| 技术 | 说明 |
| --- | --- |
| FastAPI + Uvicorn | Web 接口服务 |
| sse-starlette | SSE 流式响应 |
| openai | 调用兼容 OpenAI 格式的大模型接口（默认 DeepSeek） |
| langchain / langchain-openai / langgraph | 命令行版 Agent 示例 |
| httpx | 调用 Open-Meteo 天气与地理编码接口 |
| python-dotenv | 读取 `.env` 配置 |

### 前端（vue-project）

| 技术 | 说明 |
| --- | --- |
| Vue 3 + TypeScript + Vite | 前端框架与构建工具 |
| Element Plus | UI 组件库 |
| Pinia / Vue Router | 状态管理 / 路由 |
| UnoCSS + Sass | 样式方案 |
| @microsoft/fetch-event-source | SSE 流式请求 |
| marked + highlight.js + DOMPurify | Markdown 渲染、代码高亮、XSS 净化 |
| Vitest / Playwright | 单元测试 / 端到端测试 |

## 项目结构

```text
agent-demo/
├── python-project/               # 后端服务
│   ├── demo_api.py               # FastAPI 接口入口（前端联调使用）
│   ├── main.py                   # 命令行版 Agent 示例（LangGraph）
│   ├── functionTools/
│   │   ├── calculator.py         # 工具定义 + 流式 Agent 生成器
│   │   └── weather.py            # 天气查询实现（Open-Meteo）
│   ├── requirements.txt          # Python 依赖
│   └── .env                      # 模型配置（不提交到版本库）
├── vue-project/                  # 前端项目
│   ├── src/
│   │   ├── App.vue               # 对话页面（发送 / SSE / 上下文记忆）
│   │   ├── components/
│   │   │   └── aiAgentChat.vue   # 消息列表渲染（Markdown / 代码高亮）
│   │   ├── elementPlus/          # Element Plus 注册
│   │   ├── router/               # 路由
│   │   └── main.ts               # 应用入口
│   ├── vite.config.ts            # 端口 8080，/api 代理到后端 8000
│   └── package.json              # 前端依赖与脚本
├── .gitignore
└── README.md
```

## 环境准备

- Python 3.10+（建议使用项目自带的 `.venv` 虚拟环境）
- Node.js `^22.18.0 || >=24.12.0`
- npm

## 快速开始

### 1. 启动后端服务

```powershell
cd python-project

# 激活虚拟环境（Windows PowerShell）
.venv\Scripts\Activate.ps1

# 如提示禁止运行脚本，先执行：
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# 安装依赖
pip install -r requirements.txt
```

在 `python-project` 目录下创建 `.env` 文件（从模板复制后填入真实值）：

```env
LLM_API_KEY="sk-你的密钥"
LLM_BASE_URL="https://api.deepseek.com"
LLM_MODEL="deepseek-flash"
```

启动接口服务：

```powershell
uvicorn demo_api:app --reload
```

- 服务地址：http://127.0.0.1:8000
- 接口文档：http://127.0.0.1:8000/redoc （或 `/docs`）

### 2. 启动前端项目

```powershell
cd vue-project

npm install
npm run dev
```

- 访问地址：http://localhost:8080
- 前端已配置代理：`/api` → `http://127.0.0.1:8000`

## 接口说明

### POST `/api/chat-stream`

流式对话接口，返回 SSE 数据流。

请求体：

```json
{
  "messages": [
    { "role": "user", "content": "深圳今天天气怎么样？" }
  ]
}
```

响应：`text/event-stream`，每个事件 `data` 为一段文本片段，前端将其拼接后实时展示。

### GET `/`

健康检查接口：

```json
{ "msg": "running" }
```

## 命令行演示（可选）

`python-project/main.py` 是早期基于 `langgraph` 的命令行交互示例，直接运行：

```powershell
python main.py
```

输入问题即可对话，输入 `exit` / `退出` / `end` / `结束` 结束。注意该文件依赖 `tools` 模块，前端联调请使用 `demo_api.py`。

## 配置说明

| 变量 | 说明 |
| --- | --- |
| `LLM_API_KEY` | 大模型 API Key（请勿提交到代码仓库） |
| `LLM_BASE_URL` | 模型接口地址，兼容 OpenAI 格式 |
| `LLM_MODEL` | 模型名称，例如 `deepseek-flash` |

> 说明：`functionTools/calculator.py` 中流式请求的 `model` 目前为硬编码值 `deepseek-flash`，更换模型时请同步修改。

## 常用脚本（vue-project）

| 命令 | 说明 |
| --- | --- |
| `npm run dev` | 启动开发服务器 |
| `npm run build` | 类型检查并构建生产版本 |
| `npm run preview` | 预览生产构建 |
| `npm run test:unit` | 运行 Vitest 单元测试 |
| `npm run test:e2e` | 运行 Playwright 端到端测试 |
| `npm run lint` | 代码检查 |
| `npm run format` | 代码格式化 |

## 注意事项

- `.env` 与 `deepseek开发者参数.txt` 已被 `.gitignore` 忽略，请勿将密钥提交到仓库。
- 公网部署时请收紧 `CORSMiddleware` 的 `allow_origins`，当前为 `*`。
- 天气查询需要访问 Open-Meteo 接口，若网络受限请检查代理配置。
