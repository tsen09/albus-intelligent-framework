import { Thread } from "@/components/assistant-ui/thread";
import { AlbusRuntimeProvider } from "@/runtimes/albus-runtime";

function App() {
  return (
    <AlbusRuntimeProvider>
      <div
        className="
          flex h-dvh flex-col
          bg-zinc-950 text-zinc-100
        "
      >
        <header
          className="
            flex h-16 shrink-0 items-center
            border-b border-zinc-800 px-6
          "
        >
          <h1 className="text-xl font-semibold">
            Albus
          </h1>

          <span className="ml-3 text-xs text-zinc-500">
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