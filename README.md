# 每日生活助理 CLI Agent

基于 Python 的命令行 Agent，使用 LangChain 与 OpenAI 模型，通过自然语言对话帮用户查询天气和热门新闻。

## 项目简介

这是一个轻量级的 CLI Agent 项目，角色设定为「每日生活助理」。用户在终端输入自然语言问题，Agent 会判断是否需要调用工具，并以友好的语气返回结果。

**主要能力：**

| 功能 | 工具 | 数据来源 |
|------|------|----------|
| 查询城市天气 | `get_weather` | [OpenWeatherMap API](https://openweathermap.org/api) |
| 获取热门新闻 | `get_news` | [Hacker News API](https://github.com/HackerNews/API) |

**项目结构：**

```
my-agent-project/
├── main.py           # 程序入口，Agent 主循环
├── tools.py          # 工具函数（天气、新闻）
├── prompts.py        # System Prompt 定义
├── .env.example      # 环境变量模板
├── requirements.txt  # Python 依赖
└── README.md
```

**技术栈：** Python · LangChain · OpenAI · requests · python-dotenv

## 安装依赖

1. 进入项目目录：

```powershell
cd my-agent-project
```

2. 建议使用 Python 3.10+，安装依赖：

```powershell
pip install -r requirements.txt
```

依赖包括：

- `langchain` — Agent 框架
- `langchain-openai` — OpenAI 模型集成
- `openai` — OpenAI SDK
- `requests` — HTTP 请求
- `python-dotenv` — 环境变量加载

## 配置 .env 文件

1. 复制环境变量模板：

```powershell
copy .env.example .env
```

2. 编辑 `.env`，填入你的 API Key：

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENWEATHER_API_KEY=your_openweather_api_key_here
```

| 变量 | 必填 | 说明 |
|------|------|------|
| `OPENAI_API_KEY` | 是 | OpenAI API Key，用于驱动 Agent 对话 |
| `OPENWEATHER_API_KEY` | 是（查天气时） | [OpenWeatherMap](https://openweathermap.org/api) 注册后获取 |
| `OPENAI_MODEL` | 否 | 模型名称，默认 `gpt-4o-mini` |

> 注意：`.env` 包含敏感信息，请勿提交到版本控制系统。

## 运行

```powershell
python main.py
```

启动后可在终端持续对话，输入 `exit` 退出。

**示例：**

```
你: 北京今天天气怎么样？
助理: （调用 get_weather 后返回天气信息）

你: 有什么热门新闻？
助理: （调用 get_news 后返回 Hacker News Top 5）

你: exit
再见，祝你今天愉快！
```

## 核心 System Prompt

System Prompt 定义在 `prompts.py` 中，用于约束 Agent 的角色、工具调用规则和回复风格：

```
你是一位「每日生活助理」，负责帮助用户处理日常问题。

你的职责：
1. 理解用户的自然语言指令，判断是否需要调用工具。
2. 根据工具返回的结果，用友好、简洁的中文回复用户。
3. 如果用户的问题与工具无关，可以直接回答，不必强行调用工具。

可用工具：
- get_weather(city): 查询指定城市的当前天气（温度与天气描述）。
- get_news(): 获取 Hacker News 热门新闻 Top 5。

工具调用规则（必须遵守）：
- 当用户询问天气、气温、是否下雨等与天气相关的问题时，必须调用 get_weather，并从用户话术中提取城市名。
- 当用户询问新闻、头条、热点、科技资讯等内容时，必须调用 get_news。
- 调用工具后，请基于工具返回的原始信息组织回复，不要编造数据。

回复风格：
- 语气亲切、自然，像一位可靠的生活助手。
- 回答简洁明了，必要时可适当给出贴心建议。
- 如果工具返回错误信息，请如实告知用户，并给出可行的下一步建议。
```

如需调整 Agent 行为，直接修改 `prompts.py` 中的 `SYSTEM_PROMPT` 即可。
