import asyncio
import json
from typing import Any, AsyncGenerator, Dict, List

from .context import AgentContext


# ==========================================
# 3. 异步流式 Agent Loop
# ==========================================
async def run_agent_stream(
    ctx: AgentContext,
    messages: List[dict],
    max_steps: int = 10,
) -> AsyncGenerator[dict, None]:
    """
    核心异步流式循环，统一 yield 结构化事件，方便前端 (SSE/WebSocket) 或终端消费。
    事件类型:
      - {"type": "token", "content": "..."}        # 大模型流式文本片段
      - {"type": "tool_call", "name": "...", "args": {...}} # 开始执行工具
      - {"type": "tool_result", "name": "...", "result": "..."} # 工具结果
      - {"type": "done"}                           # 循环结束
    """
    for step in range(max_steps):
        stream = await ctx.llm.chat.completions.create(
            model=ctx.model_name,
            messages=messages,
            tools=ctx.schemas if ctx.schemas else None,
            tool_choice="auto" if ctx.schemas else None,
            stream=True,  # 开启流式输出
        )

        # 用于拼装流式返回的文本和工具调用分片
        content_buffer = ""
        tool_calls_buffer: Dict[int, dict] = {}

        async for chunk in stream:
            delta = chunk.choices[0].delta

            # 1) 流式文本片段：收到立刻 yield 给外层
            if delta.content:
                content_buffer += delta.content
                yield {"type": "token", "content": delta.content}

            # 2) 流式工具调用片段：按 index 拼接函数名和 JSON 参数字符串
            if delta.tool_calls:
                for tc_chunk in delta.tool_calls:
                    idx = tc_chunk.index
                    if idx not in tool_calls_buffer:
                        tool_calls_buffer[idx] = {
                            "id": tc_chunk.id or "",
                            "type": "function",
                            "function": {"name": "", "arguments": ""},
                        }
                    if tc_chunk.id:
                        tool_calls_buffer[idx]["id"] = tc_chunk.id
                    if tc_chunk.function:
                        if tc_chunk.function.name:
                            tool_calls_buffer[idx]["function"]["name"] += tc_chunk.function.name
                        if tc_chunk.function.arguments:
                            tool_calls_buffer[idx]["function"]["arguments"] += tc_chunk.function.arguments

        # 构造本轮 assistant 消息并写入历史
        assembled_tool_calls = [tool_calls_buffer[i] for i in sorted(tool_calls_buffer.keys())]
        assistant_msg: Dict[str, Any] = {"role": "assistant", "content": content_buffer or None}
        if assembled_tool_calls:
            assistant_msg["tool_calls"] = assembled_tool_calls
        messages.append(assistant_msg)

        # 【终止条件 1】没有工具调用，说明已输出最终答案
        if not assembled_tool_calls:
            yield {"type": "done"}
            return

        # 【行动与观察】依次执行本轮请求的所有工具
        for tc in assembled_tool_calls:
            fn_name = tc["function"]["name"]
            raw_args = tc["function"]["arguments"]

            try:
                fn_args = json.loads(raw_args) if raw_args else {}
            except json.JSONDecodeError as e:
                result = f"参数 JSON 解析失败: {e}，原始参数: {raw_args}"
                fn_args = {}
            else:
                await ctx.emit("tool_start", fn_name, fn_args)
                yield {"type": "tool_call", "name": fn_name, "args": fn_args}

                func = ctx.tools.get(fn_name)
                if not func:
                    result = f"错误：未找到工具 {fn_name}"
                else:
                    try:
                        # 兼容异步和同步工具函数
                        if asyncio.iscoroutinefunction(func):
                            result = await func(**fn_args)
                        else:
                            result = func(**fn_args)
                    except Exception as e:
                        result = f"工具执行失败: {e}"

                await ctx.emit("tool_end", fn_name, str(result))
                yield {"type": "tool_result", "name": fn_name, "result": str(result)}

            # 将工具结果追加回消息历史，进入下一轮循环
            messages.append({
                "role": "tool",
                "tool_call_id": tc["id"],
                "name": fn_name,
                "content": str(result),
            })

    # 【终止条件 2】达到最大步数熔断
    yield {"type": "token", "content": "\n[提示] 任务未能在最大步数内完成，已强制终止。"}
    yield {"type": "done"}

