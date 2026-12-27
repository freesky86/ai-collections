from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from plugins.weather import weather_plugin

import json
import os
from openai import AsyncOpenAI

from core.context import AgentContext
from core.loop import run_agent_stream

load_dotenv()

# 初始化异步客户端
client = AsyncOpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
)
ctx = AgentContext(llm_client=client, model_name="deepseek-chat")
ctx.use(weather_plugin)

app = FastAPI()


@app.post("/chat")
async def chat(prompt: str):
    messages = [
        {"role": "system", "content": "你是一个有用的助手。"},
        {"role": "user", "content": prompt},
    ]

    answer_parts = []
    tool_calls = []
    tool_results = []

    async for event in run_agent_stream(ctx, messages):
        if event["type"] == "token":
            answer_parts.append(event["content"])
        elif event["type"] == "tool_call":
            tool_calls.append(event)
        elif event["type"] == "tool_result":
            tool_results.append(event)

    return {
        "answer": "".join(answer_parts),
        "tool_calls": tool_calls,
        "tool_results": tool_results,
    }


@app.post("/chat/stream")
async def chat_stream(prompt: str):
    messages = [
        {"role": "system", "content": "你是一个有用的助手。"},
        {"role": "user", "content": prompt},
    ]

    async def event_generator():
        async for event in run_agent_stream(ctx, messages):
            yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

