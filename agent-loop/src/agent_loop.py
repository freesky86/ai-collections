import logging
import json

logger = logging.getLogger(__name__)

# 1. 定义实际可执行的工具函数
def get_weather(city: str) -> str:
    # 这里模拟调用天气 API
    logger.info("Fetching weather for city: %s", city)
    return f"{city} 今天晴，22°C，东风1-2级"

def calculate(expression: str) -> str:
    logger.info("Calculating expression: %s", expression)
    try:
        return str(eval(expression))
    except Exception as e:
        logger.error("Error calculating expression: %s", e)
        return f"计算出错: {e}"

TOOL_REGISTRY = {
    "get_weather": get_weather,
    "calculate": calculate,
}

# 2. 定义传给大模型的 Tool Schemas
TOOLS_SCHEMA = [
    {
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
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "进行数学计算",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string", "description": "数学计算表达式"}},
                "required": ["expression"],
            },
        },
    },
]

# 3. 核心 Agent Loop
def run_agent_loop(
    client,
    user_prompt: str,
    model: str,
    max_steps: int = 10,
) -> str:
    messages = [
        {"role": "system", "content": "你是一个有用的助手，必要时请调用工具解决问题。"},
        {"role": "user", "content": user_prompt},
    ]

    for step in range(max_steps):
        # 【思考与决策】调用大模型
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOLS_SCHEMA,
            tool_choice="auto",
        )
        assistant_msg = response.choices[0].message
        messages.append(assistant_msg)  # 将模型的回复（含工具调用指令）存入历史

        # 【终止条件 1】模型没有调用任何工具，说明已经得出最终答案
        if not assistant_msg.tool_calls:
            return assistant_msg.content

        # 【行动与观察】遍历并执行模型请求的所有工具（支持并行调用）
        for tool_call in assistant_msg.tool_calls:
            fn_name = tool_call.function.name
            fn_args = json.loads(tool_call.function.arguments)

            # 执行工具并捕获异常（让模型有机会看到报错并自我纠错）
            if fn_name in TOOL_REGISTRY:
                try:
                    result = TOOL_REGISTRY[fn_name](**fn_args)
                except Exception as e:
                    result = f"工具执行失败，错误信息: {str(e)}"
            else:
                result = f"错误：未找到工具 {fn_name}"

            # 将工具执行结果以 role="tool" 追加回消息历史，注意必须带上 tool_call_id
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": fn_name,
                "content": str(result),
            })

    # 【终止条件 2】超过最大步数，强制熔断
    return "任务未能在最大步数内完成，已强制终止。"