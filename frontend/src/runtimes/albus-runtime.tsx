import type { ReactNode } from "react";

import {
  AssistantRuntimeProvider,
  useLocalRuntime,
  type ChatModelAdapter,
} from "@assistant-ui/react";

import { sendChatMessage } from "@/services/chat-service";
import type { ChatMessage } from "@/types/chat";

const albusModelAdapter: ChatModelAdapter = {
  async run({ messages, abortSignal }) {
    const chatMessages: ChatMessage[] = [];

    for (const message of messages) {
      if (
        message.role !== "user" &&
        message.role !== "assistant"
      ) {
        continue;
      }

      const content = message.content
        .map((part) =>
          part.type === "text" ? part.text : "",
        )
        .join("");

      if (!content.trim()) {
        continue;
      }

      chatMessages.push({
        role: message.role,
        content,
      });
    }

    const response = await sendChatMessage(
      {
        messages: chatMessages,
      },
      abortSignal,
    );

    return {
      content: [
        {
          type: "text",
          text: response.message,
        },
      ],
    };
  },
};

interface AlbusRuntimeProviderProps {
  children: ReactNode;
}

export function AlbusRuntimeProvider({
  children,
}: AlbusRuntimeProviderProps) {
  const runtime = useLocalRuntime(albusModelAdapter);

  return (
    <AssistantRuntimeProvider runtime={runtime}>
      {children}
    </AssistantRuntimeProvider>
  );
}