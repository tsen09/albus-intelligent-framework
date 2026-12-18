import type { ChatRequest, ChatResponse, StreamResponse } from "@/types/chat";

async function postChat(request: ChatRequest, stream: boolean, signal?: AbortSignal) {
  const response = await fetch(stream ? "/api/v1/chat/stream" : "/api/v1/chat", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: stream ? "text/event-stream" : "application/json",
    },
    body: JSON.stringify(request),
    signal,
  });
  if (!response.ok) {
    throw new Error(`Albus request failed (HTTP ${response.status}).`);
  }
  return response;
}

export async function sendChatMessage(
  request: ChatRequest,
  signal?: AbortSignal,
): Promise<ChatResponse> {
  const response = await postChat(request, false, signal);
  const data = await response.json();
  if (
    typeof data?.request_id !== "string" ||
    data.message?.role !== "assistant" ||
    typeof data.message.content !== "string"
  ) {
    throw new Error("Invalid response received from Albus.");
  }
  return data;
}

// Albus emits a single JSON data line per SSE frame. Network reads can
// split a frame or contain several frames, including partial UTF-8 text.
export async function* streamChatMessage(
  request: ChatRequest,
  signal?: AbortSignal,
): AsyncGenerator<StreamResponse> {
  const response = await postChat(request, true, signal);
  if (!response.body || !response.headers.get("content-type")?.includes("text/event-stream")) {
    throw new Error("Expected an Albus event stream.");
  }
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  let requestId: string | undefined;
  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) throw new Error("Albus disconnected before completing the response.");
      buffer += value;
      let boundary: RegExpExecArray | null;
      while ((boundary = /\r?\n\r?\n/.exec(buffer))) {
        const frame = buffer.slice(0, boundary.index);
        buffer = buffer.slice(boundary.index + boundary[0].length);
        if (!frame.startsWith("data:")) continue;
        const item = JSON.parse(frame.slice(5));
        if (
          typeof item?.request_id !== "string" ||
          typeof item.content !== "string" ||
          !["token", "status", "tool_start", "tool_end", "error", "done"].includes(item.event)
        ) throw new Error("Invalid Albus stream event.");
        requestId ??= item.request_id;
        if (item.request_id !== requestId) throw new Error("Albus request ID changed.");
        if (item.event === "error") throw new Error(item.content || "Albus stream failed.");
        if (item.event === "done") return;
        yield item;
      }
    }
  } finally {
    await reader.cancel().catch(() => {});
    reader.releaseLock();
  }
}
