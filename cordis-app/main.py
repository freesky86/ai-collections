from core.context import AgentContext
from core.loop import run_agent_stream
from dotenv import load_dotenv
from plugins.weather import weather_plugin
from plugins.logger import logger_plugin
from openai import AsyncOpenAI
import os
import asyncio
import logging

logging.basicConfig(level=logging.INFO)
load_dotenv()


# ==========================================
# 4. 启动与测试入口
# ==========================================
async def main():
    # 初始化异步客户端
    client = AsyncOpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com",
    )

    # 创建上下文并挂载插件
    ctx = AgentContext(llm_client=client, model_name="deepseek-chat")
    ctx.use(weather_plugin)
    ctx.use(logger_plugin)

    # 外部维护消息历史，天然支持多轮对话
    messages = [
        {"role": "system", "content": "你是一个有用的助手，必要时请调用工具解决问题。"},
        {"role": "user", "content": "帮我查一下纽约今天的天气，并简单给我穿衣建议。"},
    ]

    try:
        async for event in run_agent_stream(ctx, messages):
            if event["type"] == "token":
                print(event["content"], end="", flush=True)
    finally:
        # 退出时自动回收所有插件注册的资源与监听器
        ctx.dispose()


if __name__ == "__main__":
    asyncio.run(main())