import type { ReactNode } from "react";

import {
  AssistantRuntimeProvider,
  useLocalRuntime,
  WebSpeechDictationAdapter,
  WebSpeechSynthesisAdapter,
  type ChatModelAdapter,
} from "@assistant-ui/react";

import { sendChatMessage, streamChatMessage } from "@/services/chat-service";
import type { ChatMessage } from "@/types/chat";

const adapters = {
  dictation: WebSpeechDictationAdapter.isSupported()
    ? new WebSpeechDictationAdapter({ language: navigator.language })
    : undefined,
  speech:
    "speechSynthesis" in window ? new WebSpeechSynthesisAdapter() : undefined,
};

const streaming = import.meta.env.VITE_CHAT_STREAMING !== "false";

const albusModelAdapter: ChatModelAdapter = {
  async *run({ messages, abortSignal }) {
    const history: ChatMessage[] = [];
    let total = 0;
    // Keep the newest contiguous history within the Pydantic limits.
    for (const message of [...messages].reverse()) {
      if (message.role === "system") continue;
      const content = message.content
        .map((part) => (part.type === "text" ? part.text : ""))
        .join("");
      if (!content.trim() && message.role === "assistant") continue;
      if (!content.trim() || content.includes("\0")) {
        throw new Error(
          "Albus requires nonblank text without null characters.",
        );
      }
      const size = Array.from(content).length;
      if (size > 32000 && history.length === 0) {
        throw new Error("Please limit your message to 32,000 characters.");
      }
      if (size > 32000 || total + size > 100000) break;
      history.unshift({ role: message.role, content });
      total += size;
      if (history.length === 50) break;
    }
    if (history.at(-1)?.role !== "user")
      throw new Error("Enter a user message.");

    const request = { messages: history };
    if (!streaming) {
      const { message } = await sendChatMessage(request, abortSignal);
      yield { content: [{ type: "text" as const, text: message.content }] };
      return;
    }

    // LocalRuntime expects the complete answer generated so far.
    let text = "";
    for await (const item of streamChatMessage(request, abortSignal)) {
      if (item.event !== "token") continue;
      text += item.content;
      yield { content: [{ type: "text" as const, text }] };
    }
  },
};

interface AlbusRuntimeProviderProps {
  children: ReactNode;
}

export function AlbusRuntimeProvider({ children }: AlbusRuntimeProviderProps) {
  const runtime = useLocalRuntime(albusModelAdapter, { adapters });

  return (
    <AssistantRuntimeProvider runtime={runtime}>
      {children}
    </AssistantRuntimeProvider>
  );
}
