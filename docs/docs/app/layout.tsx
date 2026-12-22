import './global.css';
import { RootProvider } from 'fumadocs-ui/provider/next';
import { DocsLayout } from 'fumadocs-ui/layouts/docs';
import { source } from '@/lib/source';
import { MessageCircle, BookOpen, GitBranch } from 'lucide-react';
import Link from 'next/link';

export const metadata = {
  title: { default: 'Albus documentation', template: '%s | Albus Docs' },
  icons: { icon: '/docs/favicon.ico' },
};
const app = (process.env.ALBUS_APP_URL ?? (process.env.NODE_ENV === 'development' ? 'http://127.0.0.1:3000' : '')).replace(/\/$/, '');

export default function Layout({ children }: { children: React.ReactNode }) {
  return <html lang="en" className="dark" suppressHydrationWarning>
    <body>
      <RootProvider theme={{ enabled: false }} search={{ options: { api: '/docs/search' } }}>
        <header className="mast">
          <a className="brand" href={app + '/'}><img alt="" width="34" height="34" src="/docs/albus.webp" />Albus</a>
          <Link className="docs-link" href="/">Documentation</Link>
          <nav aria-label="Resources">
            <a href={process.env.ALBUS_API_DOCS_URL || (process.env.NODE_ENV === 'development' ? 'http://127.0.0.1:8000/docs' : '/docs/first-conversation#chat-api-reference')} title="Chat API reference" aria-label="API reference"><BookOpen size={17}/><span>API reference</span></a>
            <a href="https://github.com/tsen09/albus-intelligent-framework" aria-label="GitHub"><GitBranch size={17}/><span>GitHub</span></a>
            <a className="ask" href={app + '/#chat'}><MessageCircle size={16}/>Ask Albus</a>
          </nav>
        </header>
        <DocsLayout tree={source.pageTree} nav={{title: 'Developer guide'}} themeSwitch={{enabled:false}} sidebar={{defaultOpenLevel:2}}>
          {children}
        </DocsLayout>
      </RootProvider>
    </body>
  </html>;
}
