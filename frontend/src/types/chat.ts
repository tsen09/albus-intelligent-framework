export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface ChatRequest {
  messages: ChatMessage[];
}

export interface ChatResponse {
  request_id: string;
  message: { role: "assistant"; content: string };
}

export interface StreamResponse {
  request_id: string;
  event: "token" | "status" | "tool_start" | "tool_end" | "error" | "done";
  content: string;
}
