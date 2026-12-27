import asyncio
from core.context import AgentContext

# ==========================================
# 2. 示例插件：天气查询
# ==========================================
def weather_plugin(ctx: AgentContext):
    async def get_weather(city: str) -> str:
        # 模拟异步 API 请求
        await asyncio.sleep(0.5)
        return f"{city} 今天晴，22°C"

    schema = {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "查询指定城市的当前天气",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string", "description": "城市名"}},
                "required": ["city"],
            },
        },
    }
    ctx.register_tool(schema, get_weather)