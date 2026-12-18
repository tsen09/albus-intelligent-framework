import { useEffect, useState } from "react";
import {
  ArrowLeft,
  ArrowRight,
  ArrowUpRight,
  ChevronDown,
  Layers,
  Terminal,
  Workflow,
  Database,
  Menu,
  X,
} from "lucide-react";
import { Thread } from "@/components/assistant-ui/thread";
import { AlbusLogo } from "@/components/branding/albus-logo";
import { AlbusRuntimeProvider } from "@/runtimes/albus-runtime";
import laptop from "@/assets/albus-laptop.webp";
import "./landing.css";

const topics = [
  {
    icon: Terminal,
    title: "Backend engineering",
    text: "Trace a request from a React client through FastAPI to a streaming response.",
  },
  {
    icon: Workflow,
    title: "AI agents",
    text: "Explore how a lead agent chooses tools, delegates tasks and combines results.",
  },
  {
    icon: Database,
    title: "Data & memory",
    text: "Decide what belongs in conversation history, PostgreSQL or a retrieval index.",
  },
];

const questions = [
  [
    "What is Albus?",
    "Albus is a modular framework for building intelligent applications. Its chat interface is the starting point for exploring backend engineering and agent design.",
  ],
  [
    "Can I try the chat today?",
    "Yes. The development preview streams a fixed reply so you can test the interface and stop generation. Live model responses and tool calls are still in development.",
  ],
  [
    "Where is my conversation stored?",
    "The current interface holds messages in browser memory and sends recent history to the configured Albus backend on each turn. Reloading clears the local thread.",
  ],
];

function Landing({ section }: { section: string }) {
  const [open, setOpen] = useState(false);
  useEffect(() => {
    document.getElementById(section || "overview")?.scrollIntoView();
  }, [section]);

  return (
    <div
      className="landing"
      id="overview"
      onKeyDown={(e) => {
        if (e.key === "Escape") setOpen(false);
      }}
    >
      <header className="mast">
        <div className="wrap">
          <a href="#overview" onClick={() => setOpen(false)}>
            <AlbusLogo variant="banner" className="h-11 w-auto" />
          </a>
          <nav
            className={open ? "expanded" : ""}
            id="navigation"
            onClick={() => setOpen(false)}
          >
            {["overview", "framework", "faq"].map((id) => (
              <a
                key={id}
                aria-current={
                  (section || "overview") === id ? "location" : undefined
                }
                href={"#" + id}
              >
                {id === "faq" ? "FAQ" : id[0].toUpperCase() + id.slice(1)}
              </a>
            ))}
          </nav>
          <a className="launch" href="#chat">
            Open chat <ArrowUpRight size={17} />
          </a>
          <button
            className="hamburger"
            aria-label="Toggle navigation"
            aria-controls="navigation"
            aria-expanded={open}
            onClick={() => setOpen(!open)}
          >
            {open ? <X /> : <Menu />}
          </button>
        </div>
      </header>
      <main>
        <section className="hero">
          <div className="wrap">
            <div className="hero-copy">
              <div className="eyebrow">
                <span aria-hidden="true">&gt;_</span> Intelligent application
                framework
              </div>
              <h1>
                Your technical
                <br />
                <em>companion.</em>
              </h1>
              <p>
                Explore backend systems, AI agents and the architecture behind
                intelligent applications with Albus.
              </p>
              <div className="actions">
                <a href="#chat">
                  Try Albus <ArrowRight size={19} />
                </a>
                <a href="#framework">
                  <Layers size={18} /> Explore framework
                </a>
              </div>
              <small>
                <i /> Development preview · Template responses
              </small>
            </div>
            <div className="art" aria-hidden="true">
              <img src={laptop} alt="" width="800" height="533" />
            </div>
          </div>
        </section>
        <section className="wrap framework" id="framework">
          <h2>Inside the framework</h2>
          <div className="topics">
            {topics.map(({ icon: Icon, title, text }) => (
              <article key={title}>
                <Icon size={27} strokeWidth={1.65} />
                <h3>{title}</h3>
                <p>{text}</p>
              </article>
            ))}
          </div>
        </section>
        <section className="wrap faq" id="faq">
          <h2>Frequently asked questions</h2>
          <div>
            {questions.map(([q, a]) => (
              <details key={q}>
                <summary>
                  {q}
                  <ChevronDown size={19} />
                </summary>
                <p>{a}</p>
              </details>
            ))}
          </div>
        </section>
      </main>
      <footer className="wrap">
        <AlbusLogo variant="banner" className="w-24" />
        <a href="#overview">Back to top ↑</a>
      </footer>
    </div>
  );
}

export default function App() {
  const [section, setSection] = useState(() => location.hash.slice(1));
  useEffect(() => {
    const update = () => setSection(location.hash.slice(1));
    window.addEventListener("hashchange", update);
    return () => window.removeEventListener("hashchange", update);
  }, []);
  return (
    <AlbusRuntimeProvider>
      {section === "chat" ? (
        <div className="flex h-dvh flex-col bg-[#090e15] text-zinc-100">
          <header className="flex h-16 shrink-0 items-center justify-between border-b border-zinc-800 px-5">
            <a
              href="#overview"
              className="flex items-center gap-3"
              aria-label="Back to Albus overview"
            >
              <ArrowLeft size={18} />
              <AlbusLogo variant="banner" className="h-9 w-auto" />
            </a>
            <span className="text-xs text-[#87d7ff]">Template responses</span>
          </header>
          <main className="min-h-0 flex-1">
            <Thread />
          </main>
        </div>
      ) : (
        <Landing section={section} />
      )}
    </AlbusRuntimeProvider>
  );
}
