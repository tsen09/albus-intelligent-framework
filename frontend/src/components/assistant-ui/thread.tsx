import { useRef, useState } from "react";
import {
  ActionBarPrimitive as Actions,
  BranchPickerPrimitive as Branch,
  ComposerPrimitive as Draft,
  ErrorPrimitive,
  MessagePrimitive as Message,
  ThreadPrimitive as Chat,
  useAui,
  useAuiState,
  WebSpeechDictationAdapter,
} from "@assistant-ui/react";
import { StreamdownTextPrimitive } from "@assistant-ui/react-streamdown";
import {
  ArrowUp,
  Check,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  Copy,
  Download,
  Mic,
  Pencil,
  Plus,
  RefreshCw,
  Square,
  SquarePen,
  Volume2,
} from "lucide-react";
import { AlbusLogo } from "@/components/branding/albus-logo";
import "./thread.css";

function Composer() {
  const aui = useAui();
  const input = useRef<HTMLInputElement>(null);
  const [error, setError] = useState("");
  const running = useAuiState((s) => s.thread.isRunning);
  const listening = useAuiState((s) => s.composer.dictation != null);

  async function insertFile(file: File) {
    setError("");
    if (file.size > 128000 || !/\.(txt|md|csv|json)$/i.test(file.name)) {
      setError("Choose a small TXT, Markdown, CSV or JSON file.");
      return;
    }
    const composer = aui.composer();
    try {
      const content = await file.text();
      const text = [composer.getState().text, file.name + "\n" + content]
        .filter(Boolean)
        .join("\n\n");
      if (text.length > 32000 || text.includes("\0")) {
        setError(
          "Use plain text and keep the entire message within 32,000 characters.",
        );
        return;
      }
      composer.setText(text);
    } catch {
      setError("Couldn’t read that file. Try pasting its text instead.");
    }
  }

  return (
    <Draft.Root className="chat-composer">
      {error && <p role="alert">{error}</p>}
      <div className="entry">
        <input
          type="file"
          hidden
          ref={input}
          accept=".txt,.md,.csv,.json"
          onChange={(event) => {
            const file = event.target.files?.[0];
            event.target.value = "";
            if (file) void insertFile(file);
          }}
        />
        <button
          type="button"
          title="Insert text from a file"
          aria-label="Insert text from a file"
          onClick={() => input.current?.click()}
        >
          <Plus size={21} />
        </button>
        <Draft.Input
          rows={1}
          autoFocus
          placeholder="Ask Albus anything"
          aria-label="Message Albus"
        />
        {running ? (
          <Draft.Cancel className="primary" aria-label="Stop response">
            <Square size={14} fill="currentColor" />
          </Draft.Cancel>
        ) : listening ? (
          <Draft.StopDictation className="primary" aria-label="Stop dictation">
            <Square size={14} fill="currentColor" />
          </Draft.StopDictation>
        ) : (
          <>
            {WebSpeechDictationAdapter.isSupported() && (
              <Draft.Dictate title="Dictate" aria-label="Dictate">
                <Mic size={19} />
              </Draft.Dictate>
            )}
            <Draft.Send className="primary" aria-label="Send message">
              <ArrowUp size={21} />
            </Draft.Send>
          </>
        )}
      </div>
    </Draft.Root>
  );
}

function MessageActions({ user }: { user: boolean }) {
  const copied = useAuiState((s) => s.message.isCopied);
  return (
    <div className="message-tools">
      <Branch.Root hideWhenSingleBranch>
        <Branch.Previous aria-label="Previous version">
          <ChevronLeft />
        </Branch.Previous>
        <Branch.Number /> / <Branch.Count />
        <Branch.Next aria-label="Next version">
          <ChevronRight />
        </Branch.Next>
      </Branch.Root>
      <Actions.Root hideWhenRunning>
        <Actions.Copy title="Copy" aria-label="Copy">
          {copied ? <Check className="copied" /> : <Copy />}
        </Actions.Copy>
        {user ? (
          <Actions.Edit title="Edit" aria-label="Edit">
            <Pencil />
          </Actions.Edit>
        ) : (
          <>
            <Actions.Reload title="Regenerate" aria-label="Regenerate">
              <RefreshCw />
            </Actions.Reload>
            <Actions.Speak title="Read aloud" aria-label="Read aloud">
              <Volume2 />
            </Actions.Speak>
            <Actions.StopSpeaking
              title="Stop reading"
              aria-label="Stop reading"
            >
              <Square />
            </Actions.StopSpeaking>
            <Actions.ExportMarkdown
              title="Download Markdown"
              aria-label="Download Markdown"
            >
              <Download />
            </Actions.ExportMarkdown>
          </>
        )}
      </Actions.Root>
    </div>
  );
}

function EditMessage() {
  return (
    <Draft.Root className="chat-edit">
      <Draft.Input autoFocus aria-label="Edit message" />
      <div>
        <Draft.Cancel>Cancel</Draft.Cancel>
        <Draft.Send className="primary">Send</Draft.Send>
      </div>
    </Draft.Root>
  );
}

function Reply() {
  const waiting = useAuiState(
    (s) => s.message.status?.type === "running" && !s.message.content.length,
  );
  return (
    <Message.Root className="turn">
      {waiting && (
        <span className="waiting" role="status">
          Thinking…
        </span>
      )}
      <div className="answer">
        <Message.Parts>
          {({ part }) =>
            part.type === "text" ? <StreamdownTextPrimitive /> : null
          }
        </Message.Parts>
      </div>
      <Message.Error>
        <ErrorPrimitive.Root role="alert">
          <ErrorPrimitive.Message />
        </ErrorPrimitive.Root>
      </Message.Error>
      <MessageActions user={false} />
    </Message.Root>
  );
}

export function Thread() {
  const empty = useAuiState((s) => s.thread.isEmpty);
  const running = useAuiState((s) => s.thread.isRunning);
  const aui = useAui();
  return (
    <Chat.Root className="albus-chat dark">
      <header>
        <a
          href="#overview"
          aria-label="Back to Albus overview"
          title="Back to overview"
        >
          <AlbusLogo variant="banner" className="w-28" />
        </a>
        {!empty && (
          <button
            disabled={running}
            onClick={() => aui.threads().switchToNewThread()}
          >
            <SquarePen size={17} /> New chat
          </button>
        )}
      </header>
      {empty ? (
        <main className="welcome">
          <AlbusLogo className="size-16" />
          <h1>Where should we begin?</h1>
          <Composer />
        </main>
      ) : (
        <Chat.Viewport className="conversation" role="main">
          <Chat.Messages>
            {({ message }) => {
              if (message.composer.isEditing) return <EditMessage />;
              if (message.role !== "user") return <Reply />;
              return (
                <Message.Root className="turn user-turn">
                  <div className="bubble">
                    <Message.Parts />
                  </div>
                  <MessageActions user />
                </Message.Root>
              );
            }}
          </Chat.Messages>
          <Chat.ViewportFooter className="thread-footer">
            <Chat.ScrollToBottom aria-label="Scroll to latest">
              <ChevronDown size={19} />
            </Chat.ScrollToBottom>
            <Composer />
            <p>Albus can make mistakes. Check important information.</p>
          </Chat.ViewportFooter>
        </Chat.Viewport>
      )}
    </Chat.Root>
  );
}
