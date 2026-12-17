import type {
  ChatRequest,
  ChatResponse,
} from "@/types/chat";

export async function sendChatMessage(
  request: ChatRequest,
  signal?: AbortSignal,
): Promise<ChatResponse> {
  const response = await fetch("/api/v1/chat", {
    method: "POST",

    headers: {
      "Content-Type": "application/json",
    },

    body: JSON.stringify(request),

    signal,
  });

  if (!response.ok) {
    throw new Error(
      `Albus request failed with HTTP ${response.status}`,
    );
  }

  const data: unknown = await response.json();

  if (
    typeof data !== "object" ||
    data === null ||
    !("message" in data) ||
    typeof data.message !== "string"
  ) {
    throw new Error("Invalid response received from Albus.");
  }

  return {
    message: data.message,
  };
}