# 🤖 Chainlit 多智能体聊天 UI 实现方案

本文档提供了在 **不修改 Chainlit 源码** 的情况下，通过 **插件/配置** 的方式实现"一条消息同时运行3个智能体"的完整解决方案。

---

## 📋 目录

- [方案对比](#方案对比)
- [方案 1: Chat Profiles (推荐入门)](#方案-1-chat-profiles)
- [方案 2: Custom Element (推荐进阶)](#方案-2-custom-element)
- [方案 3: React Client (完全自定义)](#方案-3-react-client)
- [快速开始](#快速开始)

---

## 🆚 方案对比

| 特性 | Chat Profiles | Custom Element | React Client |
|------|--------------|----------------|--------------|
| **难度** | ⭐ 简单 | ⭐⭐ 中等 | ⭐⭐⭐ 较难 |
| **自定义程度** | 低 | 中 | 高 |
| **UI 灵活性** | 切换式 | 嵌入式 | 完全自定义 |
| **适用场景** | 快速原型 | 中等定制 | 深度集成 |
| **开发时间** | 1-2 小时 | 1 天 | 2-3 天 |
| **维护成本** | 低 | 中 | 高 |
| **是否修改源码** | ❌ 否 | ❌ 否 | ❌ 否 |

**推荐选择：**
- 快速验证想法 → **Chat Profiles**
- 需要并排显示 → **Custom Element**
- 集成现有应用 → **React Client**

---

## 方案 1: Chat Profiles

### 📝 概述

使用 Chainlit 内置的 **Chat Profiles** 功能，通过配置文件定义多个智能体。用户可以在 UI 左上角切换智能体，或通过按钮同时查询所有智能体。

### ✅ 优点

- ✨ **零依赖**：只需要 Python 代码和配置文件
- 🚀 **快速上手**：30 分钟即可运行
- 🔧 **易于维护**：代码简洁，结构清晰
- 🎨 **原生支持**：完美融合 Chainlit UI

### ❌ 限制

- 无法同时显示多个智能体窗口（需点击切换）
- UI 定制能力有限

### 📂 文件结构

```
your_project/
├── app.py                        # 主应用代码
└── .chainlit/
    └── config.toml               # Chainlit 配置
```

### 🚀 快速开始

**1. 创建 app.py**

```python
import chainlit as cl
from typing import Optional

# 智能体定义
class GPT4Agent:
    async def process(self, message: str) -> str:
        return f"[GPT-4] 响应: {message}"

class ClaudeAgent:
    async def process(self, message: str) -> str:
        return f"[Claude] 响应: {message}"

class LocalAgent:
    async def process(self, message: str) -> str:
        return f"[Local] 响应: {message}"

AGENTS = {
    "gpt4": GPT4Agent(),
    "claude": ClaudeAgent(),
    "local": LocalAgent(),
}

# 配置智能体选项
@cl.set_chat_profiles
async def chat_profiles(user: Optional[cl.User] = None):
    return [
        cl.ChatProfile(
            name="gpt4",
            markdown_description="**GPT-4 智能体** 🤖",
            icon="https://api.dicebear.com/7.x/bottts/svg?seed=gpt4",
            default=True
        ),
        cl.ChatProfile(
            name="claude",
            markdown_description="**Claude 智能体** 🧠",
            icon="https://api.dicebear.com/7.x/bottts/svg?seed=claude"
        ),
        cl.ChatProfile(
            name="local",
            markdown_description="**本地智能体** 💻",
            icon="https://api.dicebear.com/7.x/bottts/svg?seed=local"
        ),
    ]

# 会话初始化
@cl.on_chat_start
async def on_chat_start():
    profile = cl.user_session.get("chat_profile")
    agent = AGENTS.get(profile, AGENTS["gpt4"])
    cl.user_session.set("agent", agent)

    await cl.Message(
        content=f"你好！我是 {profile.upper()} 智能体"
    ).send()

# 消息处理
@cl.on_message
async def on_message(message: cl.Message):
    agent = cl.user_session.get("agent")
    response = await agent.process(message.content)
    await cl.Message(content=response).send()
```

**2. 运行应用**

```bash
chainlit run app.py
```

**3. 访问浏览器**

```
http://localhost:8000
```

### 🎯 进阶功能：多智能体并行查询

在 `app.py` 中添加：

```python
@cl.on_chat_start
async def on_chat_start():
    # 添加"咨询所有智能体"按钮
    actions = [
        cl.Action(
            name="multi_query",
            value="",
            label="🤖 同时咨询3个智能体",
            description="并行查询所有智能体"
        )
    ]

    await cl.Message(
        content="你也可以同时咨询所有智能体！",
        actions=actions
    ).send()

@cl.action_callback("multi_query")
async def on_multi_query(action: cl.Action):
    user_message = action.value or "请介绍一下你自己"

    # 并行调用所有智能体
    import asyncio
    tasks = [agent.process(user_message) for agent in AGENTS.values()]
    results = await asyncio.gather(*tasks)

    # 显示结果
    combined = "\n\n".join([
        f"### {name.upper()}\n{result}"
        for name, result in zip(AGENTS.keys(), results)
    ])

    await cl.Message(content=combined).send()
```

**完整代码见:** [`multi_agent_chat_profiles.py`](./multi_agent_chat_profiles.py)

---

## 方案 2: Custom Element

### 📝 概述

使用 Chainlit 的 **CustomElement** 功能创建自定义 React 组件，实现三栏并排的多智能体聊天界面。

### ✅ 优点

- 🎨 **并排显示**：真正的三窗口布局
- 🔄 **实时更新**：支持流式响应
- 🎯 **中度定制**：可以自定义组件样式
- 📦 **组件化**：可复用的 React 组件

### ❌ 限制

- 需要了解 React 和 JSX
- 自定义能力受限于 Chainlit 提供的组件库

### 📂 文件结构

```
your_project/
├── app.py                        # 后端 Python 代码
├── public/
│   └── elements/
│       └── MultiAgentChat.jsx    # React 组件
└── .chainlit/
    └── config.toml
```

### 🚀 快速开始

**1. 创建目录**

```bash
mkdir -p public/elements
```

**2. 创建 JSX 组件**

保存为 `public/elements/MultiAgentChat.jsx`:

```jsx
import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { ScrollArea } from '@/components/ui/scroll-area';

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
                    className={`p-3 rounded-lg text-sm ${
                      msg.role === 'user'
                        ? 'bg-blue-100 dark:bg-blue-900'
                        : 'bg-gray-100 dark:bg-gray-800'
                    }`}
                  >
                    <div className="font-semibold text-xs">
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
```

**3. 创建后端代码**

保存为 `app.py`:

```python
import chainlit as cl
import asyncio

# 智能体定义（同方案1）
AGENTS = { ... }

@cl.on_chat_start
async def on_chat_start():
    # 创建自定义 UI 元素
    multi_agent_ui = cl.CustomElement(
        name="MultiAgentChat",
        props={
            "agents": [
                {
                    "id": "gpt4",
                    "name": "GPT-4",
                    "avatar": "🤖",
                    "messages": []
                },
                {
                    "id": "claude",
                    "name": "Claude",
                    "avatar": "🧠",
                    "messages": []
                },
                {
                    "id": "local",
                    "name": "Local",
                    "avatar": "💻",
                    "messages": []
                }
            ]
        }
    )

    cl.user_session.set("multi_agent_ui", multi_agent_ui)

    await cl.Message(
        content="# 多智能体聊天",
        elements=[multi_agent_ui]
    ).send()

@cl.on_message
async def on_message(message: cl.Message):
    ui = cl.user_session.get("multi_agent_ui")

    # 添加用户消息到所有智能体
    for agent_data in ui.props["agents"]:
        agent_data["messages"].append({
            "role": "user",
            "content": message.content
        })

    await ui.update()

    # 并行调用所有智能体
    tasks = []
    for agent_id, agent in AGENTS.items():
        task = asyncio.create_task(
            process_agent(agent, agent_id, message.content, ui)
        )
        tasks.append(task)

    await asyncio.gather(*tasks)

async def process_agent(agent, agent_id, message, ui):
    response = await agent.process(message)

    # 更新对应智能体的消息
    for agent_data in ui.props["agents"]:
        if agent_data["id"] == agent_id:
            agent_data["messages"].append({
                "role": "assistant",
                "content": response
            })
            break

    await ui.update()
```

**4. 运行**

```bash
chainlit run app.py
```

**完整代码见:** [`multi_agent_custom_element.py`](./multi_agent_custom_element.py)

---

## 方案 3: React Client

### 📝 概述

使用 `@chainlit/react-client` 在你自己的 React 应用中构建完全自定义的多智能体聊天界面。

### ✅ 优点

- 🎨 **完全自定义**：100% 控制 UI/UX
- 🔗 **无缝集成**：可嵌入现有 React 应用
- 📚 **生态丰富**：使用任何 React 库 (Tailwind, MUI, etc.)
- 🚀 **性能优化**：更好的用户体验

### ❌ 限制

- 需要独立的前后端项目
- 需要掌握 React 开发

### 📂 文件结构

```
项目根目录/
├── chainlit-backend/             # Chainlit 后端
│   ├── app.py
│   └── .chainlit/
│       └── config.toml
│
└── react-frontend/               # React 前端
    ├── src/
    │   ├── components/
    │   │   └── MultiAgentChat.tsx
    │   ├── App.tsx
    │   └── index.tsx
    ├── package.json
    └── ...
```

### 🚀 快速开始

**1. 安装依赖**

```bash
npm install @chainlit/react-client
# 或
yarn add @chainlit/react-client
```

**2. 创建 React 组件**

```tsx
import React, { useState } from 'react';
import {
  ChainlitProvider,
  useChatSession,
  useChatMessages,
  useChatInteract,
} from '@chainlit/react-client';

function MultiAgentChatApp() {
  const CHAINLIT_SERVER = 'http://localhost:8000';

  return (
    <ChainlitProvider>
      <div className="h-screen flex flex-col">
        <Header />
        <MultiAgentChatContainer />
      </div>
    </ChainlitProvider>
  );
}

function MultiAgentChatContainer() {
  const [userInput, setUserInput] = useState('');
  const { messages } = useChatMessages();
  const { sendMessage } = useChatInteract();

  const handleSend = async () => {
    await sendMessage({
      content: userInput,
      metadata: {
        multiAgent: true,
        targetAgents: ['gpt4', 'claude', 'local'],
      },
    });
    setUserInput('');
  };

  return (
    <div className="flex-1 grid grid-cols-3 gap-4 p-4">
      {/* 三栏智能体窗口 */}
      <AgentWindow agent="gpt4" messages={messages} />
      <AgentWindow agent="claude" messages={messages} />
      <AgentWindow agent="local" messages={messages} />

      {/* 输入框 */}
      <MessageInput
        value={userInput}
        onChange={setUserInput}
        onSend={handleSend}
      />
    </div>
  );
}
```

**3. 配置后端**

```python
# chainlit-backend/app.py
import chainlit as cl
import asyncio

@cl.on_message
async def on_message(message: cl.Message):
    metadata = message.metadata or {}

    if metadata.get("multiAgent"):
        target_agents = metadata.get("targetAgents", [])

        # 并行处理
        tasks = []
        for agent_id in target_agents:
            task = asyncio.create_task(
                process_and_send(agent_id, message.content)
            )
            tasks.append(task)

        await asyncio.gather(*tasks)

async def process_and_send(agent_id, content):
    response = await AGENTS[agent_id].process(content)

    await cl.Message(
        content=response,
        metadata={"agentId": agent_id}
    ).send()
```

**4. 启动项目**

```bash
# 终端 1: 启动后端
cd chainlit-backend
chainlit run app.py

# 终端 2: 启动前端
cd react-frontend
npm start
```

**完整代码见:** [`multi_agent_react_client.tsx`](./multi_agent_react_client.tsx)

---

## 🚀 快速开始

### 1️⃣ 克隆示例代码

```bash
git clone <this-repo>
cd examples
```

### 2️⃣ 选择一个方案

```bash
# 方案 1: Chat Profiles
chainlit run multi_agent_chat_profiles.py

# 方案 2: Custom Element
chainlit run multi_agent_custom_element.py

# 方案 3: React Client
# (需要分别启动前后端，见上文)
```

### 3️⃣ 访问浏览器

```
http://localhost:8000
```

---

## 📊 性能对比

| 指标 | Chat Profiles | Custom Element | React Client |
|------|--------------|----------------|--------------|
| **首屏加载** | 快 (< 1s) | 快 (< 1s) | 中等 (1-2s) |
| **消息延迟** | 低 | 低 | 极低 |
| **内存占用** | 小 | 中 | 大 |
| **并发能力** | 高 | 高 | 高 |

---

## 🎨 自定义建议

### UI 样式

```css
/* 修改智能体主题色 */
.agent-gpt4 { border-left-color: #10a37f; }
.agent-claude { border-left-color: #d97706; }
.agent-local { border-left-color: #7c3aed; }
```

### 添加功能

- ✨ **流式响应**: 使用 `cl.Step.stream_token()`
- 📊 **性能统计**: 记录每个智能体的响应时间
- 💾 **会话保存**: 使用 `cl.data_layer` 持久化
- 🔔 **通知提醒**: 某个智能体完成时通知用户

---

## ❓ 常见问题

### Q1: 如何添加更多智能体？

在 `AGENTS` 字典中添加新的智能体类即可：

```python
AGENTS = {
    "gpt4": GPT4Agent(),
    "claude": ClaudeAgent(),
    "local": LocalAgent(),
    "gemini": GeminiAgent(),  # 新增
}
```

### Q2: 如何实现流式响应？

使用 `cl.Step` 的 `stream_token()` 方法：

```python
async def process_agent(agent, message):
    async with cl.Step(name=agent.name) as step:
        async for token in agent.stream(message):
            await step.stream_token(token)
```

### Q3: 如何集成真实的 LLM API？

```python
import openai

class GPT4Agent:
    async def process(self, message: str) -> str:
        response = await openai.ChatCompletion.acreate(
            model="gpt-4",
            messages=[{"role": "user", "content": message}]
        )
        return response.choices[0].message.content
```

### Q4: 如何添加用户权限控制？

使用 Chainlit 的认证回调：

```python
@cl.password_auth_callback
async def auth_callback(username: str, password: str):
    if username == "admin" and password == "secret":
        return cl.User(identifier=username, metadata={"role": "admin"})
    return None

@cl.set_chat_profiles
async def chat_profiles(user: Optional[cl.User] = None):
    if user and user.metadata.get("role") == "admin":
        # 管理员可以访问所有智能体
        return all_profiles
    else:
        # 普通用户只能访问部分智能体
        return basic_profiles
```

---

## 📚 相关资源

- [Chainlit 官方文档](https://docs.chainlit.io/)
- [Chainlit GitHub](https://github.com/Chainlit/chainlit)
- [React Client 文档](https://docs.chainlit.io/react-client/overview)
- [自定义元素指南](https://docs.chainlit.io/custom-elements)

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📄 许可证

MIT License

---

**祝你成功实现多智能体聊天系统！🎉**
