/**
 * 多智能体聊天 UI - React Client 方案示例
 *
 * 这个方案使用 @chainlit/react-client 在你自己的 React 应用中
 * 实现完全自定义的多智能体聊天界面。
 *
 * 特点：
 * - 完全控制 UI/UX
 * - 可以集成到现有 React 应用
 * - 支持自定义布局和样式
 * - 可以使用任何 React 生态系统的库
 */

import React, { useState, useEffect } from 'react';
import {
  ChainlitProvider,
  useChatSession,
  useChatMessages,
  useChatInteract,
  useConfig,
} from '@chainlit/react-client';

// ============================================================================
// 智能体配置
// ============================================================================

const AGENTS = [
  {
    id: 'gpt4',
    name: 'GPT-4',
    avatar: '🤖',
    color: '#10a37f',
    description: 'OpenAI GPT-4 模型',
  },
  {
    id: 'claude',
    name: 'Claude',
    avatar: '🧠',
    color: '#d97706',
    description: 'Anthropic Claude 模型',
  },
  {
    id: 'local',
    name: 'Local LLM',
    avatar: '💻',
    color: '#7c3aed',
    description: '本地开源模型',
  },
];

// ============================================================================
// 主组件
// ============================================================================

function MultiAgentChatApp() {
  const CHAINLIT_SERVER = 'http://localhost:8000';

  return (
    <ChainlitProvider>
      <div className="h-screen flex flex-col bg-gray-50">
        {/* 顶部导航栏 */}
        <Header />

        {/* 主聊天区域 */}
        <MultiAgentChatContainer />
      </div>
    </ChainlitProvider>
  );
}

// ============================================================================
// 顶部导航栏
// ============================================================================

function Header() {
  return (
    <header className="bg-white border-b shadow-sm px-6 py-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            🤖 多智能体聊天系统
          </h1>
          <p className="text-sm text-gray-600">
            同时与 {AGENTS.length} 个 AI 智能体对话
          </p>
        </div>
        <ConnectionStatus />
      </div>
    </header>
  );
}

// ============================================================================
// 连接状态指示器
// ============================================================================

function ConnectionStatus() {
  const { connected, loading, error } = useChatSession();

  return (
    <div className="flex items-center gap-2">
      <div
        className={`w-3 h-3 rounded-full ${
          connected ? 'bg-green-500' : 'bg-red-500'
        }`}
      />
      <span className="text-sm text-gray-600">
        {loading ? '连接中...' : connected ? '已连接' : '未连接'}
      </span>
      {error && <span className="text-red-500 text-xs">错误</span>}
    </div>
  );
}

// ============================================================================
// 多智能体聊天容器
// ============================================================================

function MultiAgentChatContainer() {
  const [userInput, setUserInput] = useState('');
  const [agentMessages, setAgentMessages] = useState<{
    [agentId: string]: any[];
  }>({
    gpt4: [],
    claude: [],
    local: [],
  });

  const { messages } = useChatMessages();
  const { sendMessage } = useChatInteract();
  const { connected } = useChatSession();

  // 处理消息分发到不同智能体
  useEffect(() => {
    if (messages && messages.length > 0) {
      const latestMessage = messages[messages.length - 1];

      // 根据消息的 metadata 判断来自哪个智能体
      const agentId = latestMessage.metadata?.agentId;

      if (agentId && agentMessages[agentId]) {
        setAgentMessages((prev) => ({
          ...prev,
          [agentId]: [...prev[agentId], latestMessage],
        }));
      }
    }
  }, [messages]);

  // 发送消息给所有智能体
  const handleSendMessage = async () => {
    if (!userInput.trim() || !connected) return;

    const messageContent = userInput;
    setUserInput('');

    // 为每个智能体添加用户消息
    AGENTS.forEach((agent) => {
      setAgentMessages((prev) => ({
        ...prev,
        [agent.id]: [
          ...prev[agent.id],
          {
            type: 'user_message',
            output: messageContent,
            createdAt: new Date().toISOString(),
          },
        ],
      }));
    });

    // 发送消息到后端，后端会并行处理
    await sendMessage({
      content: messageContent,
      metadata: {
        multiAgent: true,
        targetAgents: AGENTS.map((a) => a.id),
      },
    });
  };

  return (
    <div className="flex-1 flex flex-col overflow-hidden">
      {/* 三栏智能体窗口 */}
      <div className="flex-1 grid grid-cols-3 gap-4 p-4 overflow-hidden">
        {AGENTS.map((agent) => (
          <AgentChatWindow
            key={agent.id}
            agent={agent}
            messages={agentMessages[agent.id]}
          />
        ))}
      </div>

      {/* 底部输入栏 */}
      <MessageInput
        value={userInput}
        onChange={setUserInput}
        onSend={handleSendMessage}
        disabled={!connected}
      />
    </div>
  );
}

// ============================================================================
// 单个智能体聊天窗口
// ============================================================================

interface AgentChatWindowProps {
  agent: typeof AGENTS[0];
  messages: any[];
}

function AgentChatWindow({ agent, messages }: AgentChatWindowProps) {
  const messagesEndRef = React.useRef<HTMLDivElement>(null);

  // 自动滚动到底部
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  return (
    <div className="bg-white rounded-lg shadow-lg flex flex-col overflow-hidden">
      {/* 智能体头部 */}
      <div
        className="px-4 py-3 border-b"
        style={{ backgroundColor: agent.color + '20' }}
      >
        <div className="flex items-center gap-2">
          <span className="text-2xl">{agent.avatar}</span>
          <div>
            <h3 className="font-semibold text-gray-900">{agent.name}</h3>
            <p className="text-xs text-gray-600">{agent.description}</p>
          </div>
        </div>
      </div>

      {/* 消息列表 */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {messages.length === 0 ? (
          <div className="text-center text-gray-400 mt-8">
            <p className="text-4xl mb-2">{agent.avatar}</p>
            <p className="text-sm">等待消息...</p>
          </div>
        ) : (
          messages.map((msg, idx) => (
            <MessageBubble key={idx} message={msg} agentColor={agent.color} />
          ))
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* 状态栏 */}
      <div className="px-4 py-2 border-t bg-gray-50">
        <div className="flex items-center justify-between text-xs text-gray-500">
          <span>{messages.length} 条消息</span>
          {messages.length > 0 && messages[messages.length - 1].streaming && (
            <span className="flex items-center gap-1">
              <span className="animate-pulse">●</span>
              正在输入...
            </span>
          )}
        </div>
      </div>
    </div>
  );
}

// ============================================================================
// 消息气泡
// ============================================================================

function MessageBubble({ message, agentColor }: any) {
  const isUser = message.type === 'user_message';

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-[80%] rounded-lg px-4 py-2 ${
          isUser
            ? 'bg-blue-500 text-white'
            : 'bg-gray-100 text-gray-900 border'
        }`}
        style={
          !isUser
            ? {
                borderLeftWidth: '3px',
                borderLeftColor: agentColor,
              }
            : {}
        }
      >
        <div className="text-sm whitespace-pre-wrap">{message.output}</div>
        <div className="text-xs mt-1 opacity-70">
          {new Date(message.createdAt).toLocaleTimeString('zh-CN', {
            hour: '2-digit',
            minute: '2-digit',
          })}
        </div>
      </div>
    </div>
  );
}

// ============================================================================
// 消息输入框
// ============================================================================

interface MessageInputProps {
  value: string;
  onChange: (value: string) => void;
  onSend: () => void;
  disabled: boolean;
}

function MessageInput({ value, onChange, onSend, disabled }: MessageInputProps) {
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      onSend();
    }
  };

  return (
    <div className="border-t bg-white px-6 py-4">
      <div className="max-w-4xl mx-auto">
        <div className="flex gap-3 items-end">
          <div className="flex-1 relative">
            <textarea
              value={value}
              onChange={(e) => onChange(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="输入消息发送给所有智能体... (Enter 发送, Shift+Enter 换行)"
              disabled={disabled}
              rows={3}
              className="w-full px-4 py-3 border rounded-lg resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 disabled:cursor-not-allowed"
            />
            <div className="absolute bottom-2 right-2 text-xs text-gray-400">
              {value.length} 字符
            </div>
          </div>
          <button
            onClick={onSend}
            disabled={disabled || !value.trim()}
            className="px-6 py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors font-medium"
          >
            发送给所有
          </button>
        </div>
        <div className="mt-2 text-xs text-gray-500 flex items-center gap-4">
          <span>💡 提示：你的消息将同时发送给 {AGENTS.length} 个智能体</span>
        </div>
      </div>
    </div>
  );
}

export default MultiAgentChatApp;

// ============================================================================
// 配套的后端代码 (app.py)
// ============================================================================

/*
# app.py - Chainlit 后端

import chainlit as cl
import asyncio
from typing import Dict

# 智能体实现（同之前的示例）
AGENTS = {
    "gpt4": GPT4Agent(),
    "claude": ClaudeAgent(),
    "local": LocalAgent(),
}

@cl.on_message
async def on_message(message: cl.Message):
    # 检查是否是多智能体请求
    metadata = message.metadata or {}

    if metadata.get("multiAgent"):
        target_agents = metadata.get("targetAgents", [])

        # 并行处理所有智能体
        tasks = []
        for agent_id in target_agents:
            if agent_id in AGENTS:
                task = asyncio.create_task(
                    process_and_send(AGENTS[agent_id], message.content)
                )
                tasks.append(task)

        await asyncio.gather(*tasks)
    else:
        # 单智能体模式
        response = await default_agent.process(message.content)
        await cl.Message(content=response).send()

async def process_and_send(agent, user_input):
    response = await agent.process(user_input)

    # 发送时携带智能体 ID
    await cl.Message(
        content=response,
        metadata={"agentId": agent.id}
    ).send()
*/

// ============================================================================
// 📦 安装依赖
// ============================================================================

/*
npm install @chainlit/react-client
# 或
yarn add @chainlit/react-client

# 如果使用 TypeScript
npm install -D @types/react @types/react-dom
*/

// ============================================================================
// 🚀 使用说明
// ============================================================================

/*
## 项目结构

your-react-app/
├── src/
│   ├── components/
│   │   └── MultiAgentChat.tsx  (本文件)
│   ├── App.tsx
│   └── index.tsx
├── package.json
└── ...

chainlit-backend/
├── app.py  (Chainlit 后端)
└── .chainlit/
    └── config.toml


## 运行步骤

1. 启动 Chainlit 后端:
   cd chainlit-backend
   chainlit run app.py --port 8000

2. 启动 React 前端:
   cd your-react-app
   npm start

3. 访问 http://localhost:3000


## 优势

✅ 完全自定义的 UI/UX
✅ 可以集成到现有 React 应用
✅ 使用任何 React 生态系统的库 (Tailwind, Material-UI, etc.)
✅ 更好的性能和用户体验
✅ 易于扩展和维护
*/
