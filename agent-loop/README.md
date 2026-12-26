# Agent Loop 示例

一个最小的 Agent Loop 示例：模型根据用户问题决定是否调用工具，执行工具后把结果送回模型，直到得到最终答案或达到最大步数。

## 功能

- 支持天气查询和数学计算两个示例工具。
- 使用 OpenAI 兼容接口调用 DeepSeek。
- 从 `.env` 读取 API Key 和模型名称。
- 缺少必需配置时，在发起请求前明确报错。
- 在每轮调用中保留工具调用和工具结果。

## 目录结构

```text
agent-loop/
├── src/
│   ├── main.py          # 程序入口
│   ├── ai_client.py     # .env 配置与 OpenAI 客户端
│   └── agent_loop.py    # Agent Loop 和工具定义
├── .env_template        # 环境变量模板
├── requirements.txt     # Python 依赖
└── README.md
```

## 安装依赖

从仓库根目录进入项目并激活共享虚拟环境：

```powershell
cd agent-loop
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
DEEPSEEK_MODEL=deepseek-chat
```

- `DEEPSEEK_API_KEY`：DeepSeek API Key。
- `DEEPSEEK_MODEL`：每次模型请求使用的模型名称。

`.env` 已被忽略，不应提交到 Git。

## 运行

从 `agent-loop` 目录执行：

```powershell
python src/main.py
```

示例问题会查询纽约当前天气。运行成功后，终端会打印模型的最终答案。

## 工作流程

```text
用户问题
   |
   v
模型决策 --> 不调用工具 --> 最终答案
   |
   v
调用工具 --> 执行工具 --> 工具结果加入消息历史
   |
   +----------> 下一轮模型决策
```

若达到 `max_steps`，程序会返回“任务未能在最大步数内完成”的提示。
