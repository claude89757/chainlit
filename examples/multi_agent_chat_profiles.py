"""
多智能体聊天 UI - Chat Profiles 方案示例

这个方案使用 Chainlit 的 Chat Profiles 功能实现多智能体支持。
用户可以在界面上切换不同的智能体，每个智能体可以有独立的配置。

特点：
- 无需修改 Chainlit 源码
- 简单易用，配置驱动
- 支持智能体切换
- 可自定义每个智能体的主题和配置
"""

import chainlit as cl
from typing import Optional, Dict, List
import asyncio


# ============================================================================
# 智能体定义
# ============================================================================

class Agent:
    """智能体基类"""
    def __init__(self, name: str, description: str, model: str):
        self.name = name
        self.description = description
        self.model = model

    async def process(self, message: str) -> str:
        """处理消息（子类实现具体逻辑）"""
        raise NotImplementedError


class SalesAgent(Agent):
    """销售智能体"""
    def __init__(self):
        super().__init__(
            name="Sales Agent",
            description="专门处理销售咨询、产品推荐",
            model="gpt-4"
        )

    async def process(self, message: str) -> str:
        # 模拟处理延迟
        await asyncio.sleep(0.5)
        return f"[销售智能体] 关于 '{message}' 的产品推荐：我们有优质的解决方案..."


class SupportAgent(Agent):
    """客服智能体"""
    def __init__(self):
        super().__init__(
            name="Support Agent",
            description="处理技术支持、问题解答",
            model="gpt-3.5-turbo"
        )

    async def process(self, message: str) -> str:
        await asyncio.sleep(0.5)
        return f"[客服智能体] 关于 '{message}' 的支持回复：我来帮您解决这个问题..."


class AnalyticsAgent(Agent):
    """分析智能体"""
    def __init__(self):
        super().__init__(
            name="Analytics Agent",
            description="数据分析、报表生成",
            model="claude-3-sonnet"
        )

    async def process(self, message: str) -> str:
        await asyncio.sleep(0.5)
        return f"[分析智能体] 关于 '{message}' 的分析结果：根据数据显示..."


# 智能体注册表
AGENTS: Dict[str, Agent] = {
    "sales": SalesAgent(),
    "support": SupportAgent(),
    "analytics": AnalyticsAgent(),
}


# ============================================================================
# Chainlit 配置
# ============================================================================

@cl.set_chat_profiles
async def chat_profiles(user: Optional[cl.User] = None):
    """
    定义可用的聊天配置文件（智能体）
    用户可以在界面左上角切换不同的智能体
    """
    return [
        cl.ChatProfile(
            name="sales",
            markdown_description="**销售智能体** 🛒\n\n专门处理产品咨询、价格查询、购买建议",
            icon="https://api.dicebear.com/7.x/bottts/svg?seed=sales",
            default=True,
            starters=[
                cl.Starter(
                    label="推荐产品",
                    message="请推荐适合初创公司的产品方案",
                ),
                cl.Starter(
                    label="价格咨询",
                    message="企业版的价格是多少？",
                ),
            ]
        ),
        cl.ChatProfile(
            name="support",
            markdown_description="**技术支持智能体** 🔧\n\n解答技术问题、故障排查、使用指南",
            icon="https://api.dicebear.com/7.x/bottts/svg?seed=support",
            starters=[
                cl.Starter(
                    label="常见问题",
                    message="如何重置密码？",
                ),
                cl.Starter(
                    label="故障报告",
                    message="登录时遇到 500 错误",
                ),
            ]
        ),
        cl.ChatProfile(
            name="analytics",
            markdown_description="**数据分析智能体** 📊\n\n提供数据洞察、生成报表、趋势分析",
            icon="https://api.dicebear.com/7.x/bottts/svg?seed=analytics",
            starters=[
                cl.Starter(
                    label="生成报表",
                    message="生成本月销售数据报表",
                ),
                cl.Starter(
                    label="趋势分析",
                    message="分析用户增长趋势",
                ),
            ]
        ),
    ]


@cl.on_chat_start
async def on_chat_start():
    """
    会话开始时的初始化
    根据用户选择的 profile 设置对应的智能体
    """
    # 获取用户选择的 profile
    chat_profile = cl.user_session.get("chat_profile")

    # 存储当前智能体
    agent = AGENTS.get(chat_profile, AGENTS["sales"])
    cl.user_session.set("agent", agent)

    # 发送欢迎消息
    await cl.Message(
        content=f"你好！我是 **{agent.description}**\n\n请告诉我你的问题，我会尽力帮助你！",
        author=agent.name
    ).send()


@cl.on_message
async def on_message(message: cl.Message):
    """
    处理用户消息
    路由到当前选择的智能体
    """
    # 获取当前智能体
    agent: Agent = cl.user_session.get("agent")

    # 显示处理状态
    async with cl.Step(name=f"{agent.name} 正在思考...", type="run") as step:
        step.input = message.content

        # 调用智能体处理
        response = await agent.process(message.content)

        step.output = response

    # 发送回复
    await cl.Message(
        content=response,
        author=agent.name
    ).send()


# ============================================================================
# 进阶：同时查询多个智能体
# ============================================================================

@cl.on_chat_start
async def on_chat_start_advanced():
    """
    进阶功能：添加"多智能体咨询"按钮
    """
    actions = [
        cl.Action(
            name="multi_agent_query",
            value="",
            label="🤖 同时咨询3个智能体",
            description="将你的问题同时发送给所有智能体"
        )
    ]

    await cl.Message(
        content="你也可以点击下方按钮，同时咨询所有智能体！",
        actions=actions
    ).send()


@cl.action_callback("multi_agent_query")
async def on_multi_agent_query(action: cl.Action):
    """
    处理多智能体查询
    并行调用所有智能体，显示在一条消息中
    """
    # 获取用户最新的问题
    user_message = action.value or "请介绍一下你自己"

    await cl.Message(
        content=f"📤 正在同时咨询 {len(AGENTS)} 个智能体..."
    ).send()

    # 并行调用所有智能体
    tasks = []
    for agent_id, agent in AGENTS.items():
        task = agent.process(user_message)
        tasks.append((agent, task))

    # 等待所有智能体响应
    results = []
    for agent, task in tasks:
        async with cl.Step(name=f"{agent.name}", type="run") as step:
            step.input = user_message
            response = await task
            step.output = response
            results.append(f"### {agent.name}\n{response}\n")

    # 合并所有响应
    combined_response = "\n".join(results)

    await cl.Message(
        content=f"## 📊 多智能体响应结果\n\n{combined_response}"
    ).send()


# ============================================================================
# 配置文件 .chainlit/config.toml
# ============================================================================

"""
将以下配置保存到 .chainlit/config.toml:

[project]
enable_telemetry = false

[features]
edit_message = true

[UI]
name = "多智能体助手"
description = "选择不同的智能体来处理你的问题"
default_theme = "dark"
"""
