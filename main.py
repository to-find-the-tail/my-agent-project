"""CLI Agent entry point."""

import os
import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

from prompts import SYSTEM_PROMPT
from tools import get_top_news, get_weather

# 加载 .env 中的 API Key 等环境变量
load_dotenv()


@tool("get_weather")
def get_weather_tool(city: str) -> str:
    """查询指定城市的当前天气。当用户询问某地天气、气温或是否下雨时必须调用。"""
    return get_weather(city)


@tool("get_news")
def get_news_tool() -> str:
    """获取 Hacker News 热门新闻 Top 5。当用户询问新闻、头条或热点时必须调用。"""
    return get_top_news()


def _configure_stdio_encoding() -> None:
    """在 Windows 终端中尽量使用 UTF-8，避免中文和特殊字符输出报错。"""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8")


def _extract_reply(messages: list) -> str:
    """从 Agent 返回的消息列表中提取最后一条 AI 回复。"""
    for message in reversed(messages):
        if isinstance(message, AIMessage):
            content = message.content
            if isinstance(content, str) and content.strip():
                return content
            if isinstance(content, list):
                text_parts = [
                    block.get("text", "")
                    for block in content
                    if isinstance(block, dict) and block.get("type") == "text"
                ]
                reply = "".join(text_parts).strip()
                if reply:
                    return reply
    return "抱歉，我暂时无法生成回复，请稍后再试。"


def build_agent():
    """
    构建 LangChain Agent。

    LangChain 1.x 使用 create_agent 实现基于工具调用的 Agent 循环，
    效果类似于旧版的 create_openai_functions_agent / ReAct 模式。
    """
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        raise RuntimeError(
            "未找到 OPENAI_API_KEY，请复制 .env.example 为 .env 并填入有效的 API Key。"
        )

    model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    llm = ChatOpenAI(model=model_name, api_key=openai_api_key, temperature=0)

    return create_agent(
        model=llm,
        tools=[get_weather_tool, get_news_tool],
        system_prompt=SYSTEM_PROMPT,
    )


def main() -> None:
    """Agent 主循环：持续接收用户输入，直到输入 exit。"""
    _configure_stdio_encoding()

    try:
        agent = build_agent()
    except RuntimeError as exc:
        print(f"启动失败：{exc}")
        return

    print("每日生活助理已启动。你可以问我天气或新闻，输入 exit 退出。\n")

    # 保留多轮对话上下文
    chat_history: list = []

    while True:
        try:
            user_input = input("你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见，祝你今天愉快！")
            break

        if not user_input:
            continue

        if user_input.lower() == "exit":
            print("再见，祝你今天愉快！")
            break

        chat_history.append(HumanMessage(content=user_input))

        try:
            result = agent.invoke({"messages": chat_history})
            chat_history = result["messages"]
            reply = _extract_reply(chat_history)
        except Exception as exc:
            reply = f"处理请求时出错：{exc}"

        print(f"\n助理: {reply}\n")


if __name__ == "__main__":
    main()
