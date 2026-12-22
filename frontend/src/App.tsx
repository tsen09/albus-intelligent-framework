import { useEffect, useRef, useState } from "react";
import { ArrowLeft, ArrowRight, ArrowUpRight, MessageCircle, X } from "lucide-react";

import { Thread } from "@/components/assistant-ui/thread";
import { AlbusLogo } from "@/components/branding/albus-logo";
import { AlbusRuntimeProvider } from "@/runtimes/albus-runtime";
import laptop from "@/assets/albus-laptop.webp";
import "./landing.css";

const repository = "https://github.com/tsen09/albus-intelligent-framework";
const loginUrl = import.meta.env.VITE_LOGIN_URL?.trim();

function Landing() {
  const dialog = useRef<HTMLDialogElement>(null);

  return (
    <div className="landing" id="overview">
      <header>
        <div className="shell">
          <AlbusLogo variant="banner" className="brand" />
          <nav aria-label="Main">
            <a href={repository + "#documentation"}>Docs</a>
            <a href={repository} target="_blank" rel="noopener noreferrer">
              GitHub <ArrowUpRight size={16} aria-hidden />
            </a>
            {loginUrl ? (
              <a className="login" href={loginUrl}>Login</a>
            ) : (
              <button className="login" onClick={() => dialog.current?.showModal()}>
                Login
              </button>
            )}
          </nav>
        </div>
      </header>
      <main className="shell">
        <div className="intro">
          <p className="eyebrow">Open-source AI harness</p>
          <h1>Build your own <span>AI assistant.</span></h1>
          <p className="summary">
            Albus brings a React chat interface, a Python backend, and reusable agents
            together in one full-stack, multi-user app.
          </p>
          <p className="detail">
            Explore the codebase, compare technical options, and turn
            requirements into a release plan. Fork the app or bring Albus
            agents into your own Python project.
          </p>
          <a className="start" href={repository + "#quick-start"}>
            Get started <ArrowRight size={18} aria-hidden />
          </a>
        </div>
        <img className="laptop" src={laptop} alt="" />
      </main>
      <a className="ask" href="#chat">
        <MessageCircle size={20} aria-hidden /> Ask Albus
      </a>
      <dialog ref={dialog} aria-labelledby="login-title">
        <form method="dialog">
          <button aria-label="Close"><X size={20} /></button>
        </form>
        <h2 id="login-title">Login unavailable</h2>
        <p>Sign-in hasn’t been configured for this Albus installation.</p>
        <a href="#chat">Open chat <ArrowRight size={16} aria-hidden /></a>
      </dialog>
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
            <span className="text-xs text-[#87d7ff]">Albus Chat</span>
          </header>
          <main className="min-h-0 flex-1">
            <Thread />
          </main>
        </div>
      ) : (
        <Landing />
      )}
    </AlbusRuntimeProvider>
  );
}
