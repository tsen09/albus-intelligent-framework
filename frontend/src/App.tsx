import { Thread } from "@/components/assistant-ui/thread";
import { AlbusLogo } from "@/components/branding/albus-logo";
import { AlbusRuntimeProvider } from "@/runtimes/albus-runtime";

function App() {
  return (
    <AlbusRuntimeProvider>
      <div className="flex h-dvh flex-col bg-zinc-950 text-zinc-100">
        <header className="flex h-16 shrink-0 items-center gap-4 border-b border-zinc-800 px-4 sm:px-6">
          <AlbusLogo
            variant="banner"
            theme="dark"
            className="h-9 w-auto sm:h-10"
          />

          <span className="hidden text-xs text-zinc-400 sm:inline">
            Intelligent Application Framework
          </span>
        </header>

        <main className="min-h-0 flex-1">
          <Thread />
        </main>
      </div>
    </AlbusRuntimeProvider>
  );
}

export default App;
