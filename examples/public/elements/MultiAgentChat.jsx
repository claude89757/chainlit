import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Avatar } from '@/components/ui/avatar';

/**
 * 多智能体聊天组件
 *
 * Props:
 * - agents: 智能体列表，每个智能体包含:
 *   - id: 智能体 ID
 *   - name: 智能体名称
 *   - avatar: 智能体头像 (emoji 或 URL)
 *   - color: 智能体主题色
 *   - messages: 消息列表
 *     - role: "user" | "assistant"
 *     - content: 消息内容
 */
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
                {agent.messages && agent.messages.length > 0 ? (
                  agent.messages.map((msg, idx) => (
                    <div
                      key={idx}
                      className={`p-3 rounded-lg text-sm ${
                        msg.role === 'user'
                          ? 'bg-blue-100 dark:bg-blue-900 ml-4'
                          : 'bg-gray-100 dark:bg-gray-800 mr-4'
                      }`}
                    >
                      <div className="font-semibold text-xs mb-1">
                        {msg.role === 'user' ? 'You' : agent.name}
                      </div>
                      <div className="whitespace-pre-wrap">{msg.content}</div>
                    </div>
                  ))
                ) : (
                  <div className="text-center text-gray-400 mt-8">
                    <p className="text-3xl mb-2">{agent.avatar}</p>
                    <p className="text-xs">等待消息...</p>
                  </div>
                )}
              </div>
            </ScrollArea>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
