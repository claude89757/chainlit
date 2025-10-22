"""
多智能体聊天 UI - Custom Element 方案示例

这个方案使用 Chainlit 的 CustomElement 功能实现多智能体并行显示。
通过自定义 React 组件在前端展示3个智能体的响应。

特点：
- 使用自定义 React 组件
- 可以实现并排三栏布局
- 支持实时流式更新
- 完全自定义 UI 样式
"""

import chainlit as cl
from typing import Dict, List
import asyncio
import json


# ============================================================================
# 智能体定义
# ============================================================================

class Agent:
    """智能体基类"""
    def __init__(self, id: str, name: str, avatar: str, color: str):
        self.id = id
        self.name = name
        self.avatar = avatar
        self.color = color

    async def process(self, message: str) -> str:
        """处理消息并返回响应"""
        raise NotImplementedError


class GPT4Agent(Agent):
    def __init__(self):
        super().__init__(
            id="gpt4",
            name="GPT-4 Agent",
            avatar="🤖",
            color="#10a37f"
        )

    async def process(self, message: str) -> str:
        await asyncio.sleep(1)
        return f"[GPT-4] 我理解你的问题是关于 '{message}'。基于我的知识，我建议..."


class ClaudeAgent(Agent):
    def __init__(self):
        super().__init__(
            id="claude",
            name="Claude Agent",
            avatar="🧠",
            color="#d97706"
        )

    async def process(self, message: str) -> str:
        await asyncio.sleep(1.2)
        return f"[Claude] 针对 '{message}'，我的分析是：从多个角度来看..."


class LocalAgent(Agent):
    def __init__(self):
        super().__init__(
            id="local",
            name="Local LLM Agent",
            avatar="💻",
            color="#7c3aed"
        )

    async def process(self, message: str) -> str:
        await asyncio.sleep(0.8)
        return f"[Local LLM] 关于 '{message}' 的本地模型响应：根据训练数据..."


# 初始化智能体
AGENTS = {
    "gpt4": GPT4Agent(),
    "claude": ClaudeAgent(),
    "local": LocalAgent(),
}


# ============================================================================
# Chainlit 主逻辑
# ============================================================================

@cl.on_chat_start
async def on_chat_start():
    """初始化多智能体 UI"""

    # 创建自定义元素来显示多智能体界面
    multi_agent_ui = cl.CustomElement(
        name="MultiAgentChat",
        props={
            "agents": [
                {
                    "id": agent.id,
                    "name": agent.name,
                    "avatar": agent.avatar,
                    "color": agent.color,
                    "messages": []
                }
                for agent in AGENTS.values()
            ]
        }
    )

    # 保存到会话
    cl.user_session.set("multi_agent_ui", multi_agent_ui)

    # 发送欢迎消息
    await cl.Message(
        content="# 🤖 多智能体聊天系统\n\n你的消息将同时发送给 **3个智能体**，它们会并行处理并返回各自的响应。",
        elements=[multi_agent_ui]
    ).send()


@cl.on_message
async def on_message(message: cl.Message):
    """
    处理用户消息
    同时发送给3个智能体并行处理
    """
    user_input = message.content

    # 获取自定义 UI 元素
    multi_agent_ui: cl.CustomElement = cl.user_session.get("multi_agent_ui")

    # 添加用户消息到所有智能体的消息列表
    current_props = multi_agent_ui.props
    for agent_data in current_props["agents"]:
        agent_data["messages"].append({
            "role": "user",
            "content": user_input
        })

    # 更新 UI
    await multi_agent_ui.update()

    # 创建主步骤
    async with cl.Step(name="多智能体并行处理", type="run") as main_step:
        main_step.input = user_input

        # 并行调用所有智能体
        tasks = []
        for agent_id, agent in AGENTS.items():
            task = asyncio.create_task(
                process_agent(agent, user_input, multi_agent_ui)
            )
            tasks.append(task)

        # 等待所有智能体完成
        results = await asyncio.gather(*tasks)

        main_step.output = f"完成！收到 {len(results)} 个智能体的响应"

    # 可选：发送汇总消息
    await cl.Message(
        content="✅ 所有智能体已完成响应"
    ).send()


async def process_agent(agent: Agent, message: str, ui_element: cl.CustomElement):
    """
    单个智能体的处理逻辑
    更新对应的 UI 区域
    """
    # 创建智能体专属步骤
    async with cl.Step(name=agent.name, type="llm") as step:
        step.input = message

        # 调用智能体处理
        response = await agent.process(message)

        # 更新 UI 中的智能体消息
        current_props = ui_element.props
        for agent_data in current_props["agents"]:
            if agent_data["id"] == agent.id:
                agent_data["messages"].append({
                    "role": "assistant",
                    "content": response
                })
                break

        # 更新自定义元素
        await ui_element.update()

        step.output = response

    return response


# ============================================================================
# 自定义 React 组件
# 保存到: public/elements/MultiAgentChat.jsx
# ============================================================================

MULTI_AGENT_CHAT_JSX = """
import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Avatar } from '@/components/ui/avatar';

export default function MultiAgentChat({ agents }) {
  return (
    <div className="grid grid-cols-3 gap-4 w-full">
      {agents.map((agent) => (
        <Card key={agent.id} className="h-96">
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2">
              <span className="text-2xl">{agent.avatar}</span>
              <span className="text-sm">{agent.name}</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ScrollArea className="h-72 pr-4">
              <div className="space-y-3">
                {agent.messages.map((msg, idx) => (
                  <div
                    key={idx}
                    className={`p-3 rounded-lg text-sm $\{
                      msg.role === 'user'
                        ? 'bg-blue-100 dark:bg-blue-900 ml-4'
                        : 'bg-gray-100 dark:bg-gray-800 mr-4'
                    }`}
                  >
                    <div className="font-semibold text-xs mb-1">
                      {msg.role === 'user' ? 'You' : agent.name}
                    </div>
                    <div>{msg.content}</div>
                  </div>
                ))}
              </div>
            </ScrollArea>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
"""


# ============================================================================
# 使用说明
# ============================================================================

"""
## 📁 文件结构

your_project/
├── app.py  (本文件)
├── public/
│   └── elements/
│       └── MultiAgentChat.jsx  (自定义 React 组件)
└── .chainlit/
    └── config.toml


## 🚀 运行步骤

1. 创建 public/elements 目录：
   mkdir -p public/elements

2. 创建 MultiAgentChat.jsx 文件：
   将上面的 MULTI_AGENT_CHAT_JSX 内容保存到:
   public/elements/MultiAgentChat.jsx

3. 配置 .chainlit/config.toml：
   [UI]
   name = "多智能体聊天"
   default_theme = "dark"

4. 运行应用：
   chainlit run app.py

5. 在浏览器中访问并测试


## 🎨 自定义样式

你可以在 MultiAgentChat.jsx 中自定义：
- 布局（grid-cols-3 改为其他列数）
- 颜色主题
- 消息样式
- 添加加载动画
- 添加错误处理


## 🔧 进阶功能

1. 添加流式响应：
   - 使用 cl.Step.stream_token() 逐字输出
   - 实时更新 CustomElement

2. 添加智能体切换：
   - 允许用户选择性启用/禁用智能体
   - 动态调整布局

3. 添加性能对比：
   - 显示每个智能体的响应时间
   - 统计 token 使用量

4. 添加投票功能：
   - 用户可以为最佳响应投票
   - 收集反馈数据
"""
