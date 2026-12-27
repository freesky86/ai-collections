# Cordis 应用示例

一个基于 Cordis "一切皆插件"思想实现的可运行 Agent Loop 示例。应用使用插件注册工具和事件钩子，通过异步流式接口调用模型，并把工具调用与结果保留在消息历史中。

## 功能

- 使用 `AgentContext` 集中管理模型客户端、工具、事件钩子和清理动作。
- 支持插件式注册工具，以及同步、异步工具函数。
- 使用 `run_agent_stream` 输出结构化流式事件。
- 提供 FastAPI REST API，支持普通 JSON 响应和 Server-Sent Events（SSE）流式响应。
- 通过 `tool_start` 和 `tool_end` 钩子无侵入地接入日志。
- 支持外部维护多轮消息历史。
- 退出时自动注销工具、移除监听器并清理注册的副作用。

## 目录结构

```text
cordis-app/
├── main.py             # 程序入口
├── server.py           # FastAPI REST API 入口
├── core/
│   ├── context.py      # 上下文、插件、工具与钩子管理
│   └── loop.py         # 异步 Agent Loop 和流式事件
├── plugins/
│   ├── weather.py      # 天气工具插件
│   └── logger.py       # 日志钩子插件
├── .env_template       # 环境变量模板
├── requirements.txt    # Python 依赖
└── README.md
```

## 安装依赖

从仓库根目录进入项目并激活共享虚拟环境：

```powershell
cd cordis-app
..\myvenv\Scripts\Activate.ps1
```

然后安装依赖：

```powershell
uv pip install -r requirements.txt
```

## 配置

复制环境变量模板：

```powershell
Copy-Item .env_template .env
```

编辑 `.env`：

```dotenv
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxx
```

`DEEPSEEK_API_KEY` 是调用 DeepSeek API 所需的 Key。当前应用固定使用 `deepseek-chat` 模型。

`.env` 已被忽略，不应提交到 Git。

## 运行

从 `cordis-app` 目录执行：

```powershell
python main.py
```

示例问题会查询纽约当天的天气并给出穿衣建议。运行时会流式输出模型回答，并在工具调用前后打印日志。

## REST API

确保已完成上面的 `.env` 配置，然后从 `cordis-app` 目录启动 API 服务：

```powershell
uvicorn server:app --reload
```

也可以使用 FastAPI CLI 启动开发服务器：

```powershell
fastapi dev server.py
```

服务默认运行在 `http://127.0.0.1:8000`，也可以访问 `http://127.0.0.1:8000/docs` 查看交互式 API 文档。两个接口都通过 `prompt` 查询参数接收用户输入：

| 方法 | 路径 | 响应 |
| --- | --- | --- |
| `POST` | `/chat?prompt=...` | JSON，包含 `answer`、`tool_calls` 和 `tool_results` |
| `POST` | `/chat/stream?prompt=...` | SSE 流，逐条发送 Agent 事件 |

普通响应示例：

```powershell
curl.exe -X POST --get --data-urlencode "prompt=帮我查一下纽约今天的天气" http://127.0.0.1:8000/chat
```

流式响应示例：

```powershell
curl.exe -N -X POST --get --data-urlencode "prompt=帮我查一下纽约今天的天气" http://127.0.0.1:8000/chat/stream
```

流式接口以 `text/event-stream` 返回数据，每条事件的 JSON 内容位于 SSE 的 `data` 字段中。当前 API 每次请求处理一个 prompt，不会在请求之间保存对话历史。

## 工作流程

```text
用户消息
   |
   v
模型流式响应 --> 无工具调用 --> 输出最终答案
   |
   v
工具调用 --> tool_start 钩子 --> 执行工具 --> tool_end 钩子
   |
   v
工具结果加入消息历史 --> 下一轮模型决策
```

若达到 `max_steps`，程序会输出任务未能在最大步数内完成的提示并结束。

## 参考资料

- [Cordis 论文：A Programming Paradigm for Spatiotemporal Composability](https://arxiv.org/abs/2608.25512)
- [论文仓库](https://github.com/cordiverse/paper)
- [Cordis 源码](https://github.com/cordiverse/cordis)
