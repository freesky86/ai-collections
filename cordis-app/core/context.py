import asyncio
from typing import Callable, Dict, List
from openai import AsyncOpenAI


# ==========================================
# 1. 核心上下文容器 (模拟 Cordis 的 Context)
# ==========================================
class AgentContext:
    def __init__(self, llm_client: AsyncOpenAI, model_name: str = "deepseek-chat"):
        self.llm = llm_client
        self.model_name = model_name
        self.tools: Dict[str, Callable] = {}
        self.schemas: List[dict] = []
        self.hooks: Dict[str, List[Callable]] = {}
        self._cleanups: List[Callable] = []  # 副作用回收栈

    def register_tool(self, schema: dict, func: Callable):
        """注册工具（支持同步和异步函数），并自动记录回收动作"""
        name = schema["function"]["name"]
        self.tools[name] = func
        self.schemas.append(schema)
        self._cleanups.append(lambda: self._unregister_tool(name))

    def _unregister_tool(self, name: str):
        self.tools.pop(name, None)
        self.schemas = [s for s in self.schemas if s["function"]["name"] != name]

    def on(self, event_name: str, callback: Callable):
        """注册事件钩子（如 on_tool_start, on_tool_end），用于日志/计费/审批插件"""
        self.hooks.setdefault(event_name, []).append(callback)
        self._cleanups.append(lambda: self._off(event_name, callback))

    def _off(self, event_name: str, callback: Callable):
        if event_name in self.hooks and callback in self.hooks[event_name]:
            self.hooks[event_name].remove(callback)

    async def emit(self, event_name: str, *args, **kwargs):
        """触发事件钩子"""
        for cb in self.hooks.get(event_name, []):
            if asyncio.iscoroutinefunction(cb):
                await cb(*args, **kwargs)
            else:
                cb(*args, **kwargs)

    def use(self, plugin_fn: Callable[["AgentContext"], None]):
        """挂载插件"""
        plugin_fn(self)

    def dispose(self):
        """卸载并自动回收所有副作用（工具、监听器等）"""
        for cleanup in reversed(self._cleanups):
            cleanup()
        self._cleanups.clear()

