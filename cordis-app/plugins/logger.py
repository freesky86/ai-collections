
from core.context import AgentContext


def logger_plugin(ctx: AgentContext):
    """通过钩子无侵入地接入日志监控"""
    async def on_tool_start(name: str, args: dict):
        print(f"\n[Hook 日志] 开始调用工具 -> {name}({args})")

    async def on_tool_end(name: str, result: str):
        print(f"[Hook 日志] 工具执行完毕 <- {name} 返回: {result}\n")

    ctx.on("tool_start", on_tool_start)
    ctx.on("tool_end", on_tool_end)
    