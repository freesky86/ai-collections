# AI Collections

用于收集和实验 AI 应用开发范式的项目集合。

## 项目列表

| 项目 | 说明 | 状态 |
| --- | --- | --- |
| [agent-loop](./agent-loop/) | 基于工具调用的 Agent Loop 示例，演示模型决策、工具执行和观察反馈 | 可运行 |
| [cordis-app](./cordis-app/) | 基于 Cordis "一切皆插件"思想的可运行 Agent Loop 示例，支持插件、工具和事件钩子 | 可运行 |

## 环境准备

项目使用共享的 Python 虚拟环境。以下命令在仓库根目录执行：

```powershell
uv venv myvenv
```

在 PyCharm 中配置解释器：

1. 打开 **Settings -> Project: ai-collections -> Python Interpreter**。
2. 点击右侧的 **Add Interpreter**。
3. 选择 **Existing**。
4. 解释器类型选择 **Python**。
5. Python 路径选择 `myvenv/Scripts/python.exe`。

各子项目的依赖、环境变量和运行方式请查看对应目录的 README。
