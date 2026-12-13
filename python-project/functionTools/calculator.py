import json
import re
from openai import OpenAI
import os
from .weather import fetch_raw_weather, clean_location
from dotenv import load_dotenv
load_dotenv()


client = OpenAI(
 api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL"),
)

# ========== 工具定义 ==========
tools = [
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "计算数学表达式。当用户需要做加减乘除、算术运算时调用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "数学表达式，例如：1+2*3、(10-4)/2",
                    }
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": (
                "查询指定城市当前或未来天气。当用户询问天气、是否下雨/下雪、"
                "要不要带伞、穿什么衣服、明天天气如何等问题时调用。"
                "location 只填城市名，不要带'天气''下雨了吗''怎么样'等修饰词，"
                "也不要把'今天''明天'填进 location。"
                "day 填 today / tomorrow / day_after_tomorrow，默认 today。"
                "如果用户没提城市，不要猜测，先向用户询问城市。"
                "拿到数据后，根据 weather_code、description、降水概率自行判断，"
                "用自然口语回答，不要罗列字段。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string", "description": "城市名称，如：深圳、北京"},
                    "day": {
                        "type": "string",
                        "enum": ["today", "tomorrow", "day_after_tomorrow"],
                        "description": "要查哪天的天气，默认 today",
                    },
                },
                "required": ["location"],
            },
        },
    },
]


# ========== 计算器实现（替换成你原有的） ==========
def calculate(expression: str) -> str:
    try:
        # 只允许数字和运算符，防止任意代码执行
        if not re.fullmatch(r"[0-9+\-*/().\s]+", expression):
            return "表达式包含非法字符"
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"计算失败：{e}"


# ========== 统一 Agent 流式生成器 ==========
async def stream_generator(messages: list[dict]):
    """
    统一对话入口：计算器 + 天气。
    产出格式：yield {"data": "文本片段"}
    """
    while True:
        stream = client.chat.completions.create(
            model="deepseek-flash",
            messages=messages,
            tools=tools,
            stream=True,
            extra_body={"thinking": {"type": "disabled"}},
        )

        text_parts = []
        tool_calls_acc = {}
        finish_reason = None

        for chunk in stream:
            delta = chunk.choices[0].delta
            finish_reason = chunk.choices[0].finish_reason

            if delta.content:
                text = delta.content.replace("\r", "").replace("\n", "")
                if text:
                    text_parts.append(text)
                    yield {"data": text}

            if delta.tool_calls:
                for tc in delta.tool_calls:
                    idx = tc.index
                    acc = tool_calls_acc.setdefault(idx, {
                        "id": None, "name": None, "arguments": ""
                    })
                    if tc.id:
                        acc["id"] = tc.id
                    if tc.function and tc.function.name:
                        acc["name"] = tc.function.name
                    if tc.function and tc.function.arguments:
                        acc["arguments"] += tc.function.arguments

        # 没有工具调用 → 本轮就是最终回答
        if not tool_calls_acc:
            messages.append({"role": "assistant", "content": "".join(text_parts)})
            return

        # 有工具调用 → 追加 assistant tool_calls
        assistant_msg = {
            "role": "assistant",
            "content": "".join(text_parts) or None,
            "tool_calls": [
                {
                    "id": acc["id"],
                    "type": "function",
                    "function": {"name": acc["name"], "arguments": acc["arguments"]},
                }
                for acc in tool_calls_acc.values()
            ],
        }
        messages.append(assistant_msg)

        # 执行工具
        for acc in tool_calls_acc.values():
            name = acc["name"]
            args = json.loads(acc["arguments"] or "{}")

            if name == "calculate":
                result = calculate(args.get("expression", ""))
            elif name == "get_weather":
                city = clean_location(args.get("location", ""))
                day = args.get("day", "today")
                data = await fetch_raw_weather(city, day)
                result = json.dumps(data, ensure_ascii=False)
            else:
                result = f"未知工具：{name}"

            messages.append({
                "role": "tool",
                "tool_call_id": acc["id"],
                "content": result,
            })