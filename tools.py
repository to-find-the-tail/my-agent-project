"""Tool function definitions for the Agent."""

import os
from typing import Any

import requests
from pydantic import BaseModel, Field


class WeatherInput(BaseModel):
    """OpenWeatherMap 查询参数。"""

    city: str = Field(..., min_length=1, description="要查询天气的城市名称")


class NewsItem(BaseModel):
    """Hacker News 单条新闻。"""

    rank: int = Field(..., ge=1, description="新闻排名")
    story_id: int = Field(..., ge=1, description="Hacker News 故事 ID")
    title: str = Field(..., min_length=1, description="新闻标题")


# OpenWeatherMap 当前天气 API
OPENWEATHER_API_URL = "https://api.openweathermap.org/data/2.5/weather"

# Hacker News Firebase API
HN_TOP_STORIES_URL = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{item_id}.json"

# 请求超时时间（秒）
REQUEST_TIMEOUT = 10


def get_weather(city: str) -> str:
    """
    查询指定城市的当前天气。

    使用 OpenWeatherMap API，需要环境变量 OPENWEATHER_API_KEY。
    """
    # 使用 Pydantic 校验输入参数
    params = WeatherInput(city=city)

    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        return "错误：未找到环境变量 OPENWEATHER_API_KEY，请在 .env 文件中配置。"

    try:
        response = requests.get(
            OPENWEATHER_API_URL,
            params={
                "q": params.city,
                "appid": api_key,
                "units": "metric",  # 使用摄氏度
                "lang": "zh_cn",  # 返回中文天气描述
            },
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        data: dict[str, Any] = response.json()
    except requests.HTTPError:
        if response.status_code == 404:
            return f"错误：未找到城市「{params.city}」，请检查城市名称是否正确。"
        if response.status_code == 401:
            return "错误：OpenWeatherMap API Key 无效，请检查 OPENWEATHER_API_KEY。"
        return f"错误：天气 API 请求失败（HTTP {response.status_code}）。"
    except requests.RequestException as exc:
        return f"错误：无法连接天气服务，{exc}"

    # 解析 API 返回结果
    temperature = data["main"]["temp"]
    description = data["weather"][0]["description"]
    city_name = data.get("name", params.city)

    return f"{city_name} 当前天气：{temperature:.1f}°C，{description}"


def get_top_news() -> str:
    """
    获取 Hacker News 热门新闻 Top 5。

    先拉取 top stories ID 列表，再逐个获取标题并格式化输出。
    """
    try:
        # 1. 获取热门故事 ID 列表
        response = requests.get(HN_TOP_STORIES_URL, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        story_ids: list[int] = response.json()
    except requests.RequestException as exc:
        return f"错误：无法获取 Hacker News 热门列表，{exc}"

    if not story_ids:
        return "当前没有可用的 Hacker News 热门新闻。"

    # 2. 取前 5 个 ID，逐个获取详情
    top_ids = story_ids[:5]
    news_items: list[NewsItem] = []

    for rank, story_id in enumerate(top_ids, start=1):
        try:
            item_response = requests.get(
                HN_ITEM_URL.format(item_id=story_id),
                timeout=REQUEST_TIMEOUT,
            )
            item_response.raise_for_status()
            item_data: dict[str, Any] = item_response.json()
        except requests.RequestException:
            # 单条失败时跳过，继续处理其余新闻
            continue

        title = item_data.get("title")
        if not title:
            continue

        news_items.append(
            NewsItem(rank=rank, story_id=story_id, title=title)
        )

    if not news_items:
        return "错误：未能获取任何 Hacker News 新闻标题。"

    # 3. 格式化为可读字符串
    lines = ["Hacker News Top 5 热门新闻："]
    for item in news_items:
        lines.append(f"{item.rank}. [{item.story_id}] {item.title}")

    return "\n".join(lines)


if __name__ == "__main__":
    # 本地快速测试（需先配置 OPENWEATHER_API_KEY）
    from dotenv import load_dotenv

    load_dotenv()

    print(get_weather("Beijing"))
    print()
    print(get_top_news())
