import {
  ComposerPrimitive,
  ErrorPrimitive,
  useAuiState,
  MessagePrimitive,
  ThreadPrimitive,
} from "@assistant-ui/react";

import { StreamdownTextPrimitive } from "@assistant-ui/react-streamdown";

import { ArrowUp, Square } from "lucide-react";

import { AlbusLogo } from "@/components/branding/albus-logo";

function UserMessage() {
  return (
    <MessagePrimitive.Root
      className="flex justify-end py-3"
    >
      <div
        className="
          max-w-[80%] rounded-2xl
          bg-zinc-800 px-5 py-3
          text-zinc-100 whitespace-pre-wrap
        "
      >
        <MessagePrimitive.Parts />
      </div>
    </MessagePrimitive.Root>
  );
}

function AssistantMessage() {
  return (
    <MessagePrimitive.Root
      className="flex items-start gap-4 py-5"
    >
      <div aria-hidden="true" className="shrink-0">
        <AlbusLogo variant="icon" theme="dark" className="size-10" />
      </div>

      <div className="min-w-0 flex-1">
        <div className="mb-2 font-semibold">
          Albus
        </div>

        <div className="whitespace-pre-wrap leading-7">
          <div className="leading-7">
            <MessagePrimitive.Parts>
              {({ part }) =>
                part.type === "text" ? <StreamdownTextPrimitive /> : null
              }
            </MessagePrimitive.Parts>
          </div>
          <MessagePrimitive.Error>
            <ErrorPrimitive.Root role="alert" className="mt-2 text-sm text-red-400">
              <ErrorPrimitive.Message />
            </ErrorPrimitive.Root>
          </MessagePrimitive.Error>
        </div>
      </div>
    </MessagePrimitive.Root>
  );
}

export function Thread() {
  const running = useAuiState((state) => state.thread.isRunning);
  return (
    <ThreadPrimitive.Root
      className="flex h-full flex-col"
    >
      <ThreadPrimitive.Viewport
        className="min-h-0 flex-1 overflow-y-auto"
      >
        <div className="mx-auto max-w-3xl px-6 py-8">
          <ThreadPrimitive.Empty>
            <div
              className="
                flex flex-col items-center
                justify-center pt-32 text-center
              "
            >
              <AlbusLogo
              variant="icon"
              theme="dark"
              className="mb-6 size-24"
            />

            <h1 className="text-3xl font-semibold">
                How can I help you today?
              </h1>

              <p className="mt-3 text-zinc-400">
                Explore ideas, solve problems and build
                intelligent applications with Albus.
              </p>
            </div>
          </ThreadPrimitive.Empty>

          <ThreadPrimitive.Messages>
            {({ message }) =>
              message.role === "user" ? (
                <UserMessage />
              ) : (
                <AssistantMessage />
              )
            }
          </ThreadPrimitive.Messages>
        </div>
      </ThreadPrimitive.Viewport>

      <div className="mx-auto w-full max-w-3xl px-6 pb-6">
        <ComposerPrimitive.Root
          className="
            flex items-end gap-3 rounded-2xl
            border border-zinc-700 bg-zinc-900 p-3
          "
        >
          <ComposerPrimitive.Input
            placeholder="Ask Albus anything..."
            className="
              max-h-48 min-h-10 flex-1 resize-none
              bg-transparent px-2 py-2
              text-zinc-100 outline-none
              placeholder:text-zinc-500
            "
          />

          {running ? (
            <ComposerPrimitive.Cancel
              aria-label="Stop response"
              className="flex size-10 items-center justify-center rounded-xl bg-violet-600 text-white hover:bg-violet-500"
            >
              <Square size={16} fill="currentColor" />
            </ComposerPrimitive.Cancel>
          ) : (
            <ComposerPrimitive.Send
              aria-label="Send message"
              className="
                flex size-10 items-center justify-center
                rounded-xl bg-violet-600 text-white
                hover:bg-violet-500
                disabled:opacity-40
              "
            >
              <ArrowUp size={20} />
            </ComposerPrimitive.Send>
          )}
        </ComposerPrimitive.Root>

        <p className="mt-3 text-center text-xs text-zinc-500">
          Albus can make mistakes. Verify important information.
        </p>
      </div>
    </ThreadPrimitive.Root>
  );
}
