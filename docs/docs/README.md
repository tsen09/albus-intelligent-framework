# Albus documentation

A standalone Next.js and Fumadocs application mounted at `/docs`. Keep this directory alongside `frontend/`, `backend/` and `albus.sh`. The existing `.docs/` folder can continue to hold planning and design documents.

## Run with Albus

From the repository root, use Node 24 and your normal Albus development environment.

```bash
./albus.sh setup
./albus.sh run
```

Setup installs and builds both browser projects. Run starts FastAPI, Vite and Next.js together. Open [Documentation](http://127.0.0.1:3000/docs) through Vite. The frontend proxies the whole path, including search, assets and nested pages, to the Next.js process on loopback. FastAPI's [Swagger UI](http://127.0.0.1:8000/docs) remains separate. Ctrl+C stops the group.

| Launcher setting | Default | Purpose |
| --- | --- | --- |
| `ALBUS_DOCS_PORT` | `3001` | Internal Next.js port, distinct from the UI and API |
| `ALBUS_DOCS_MODE` | `start` | Serve the build from setup. Use `dev` for live editing. |

Set these in your root environment file or shell. Before changing modes stop the previous process. To update the normal build after editing MDX, run `npm --prefix docs run build` and restart Albus. The launcher also supports backend-only operation with `ALBUS_FRONTEND__ENABLED=false`. Export that variable in the shell for setup to skip both JavaScript projects.

## Run only the documentation

```bash
cd docs
npm ci
npm run dev
```

Open [the standalone guide](http://127.0.0.1:3001/docs). No live API or model key is required to read the docs. Use Ctrl+K or Cmd+K to search.

## Build and serve

```bash
npm run build
npm start
```

The Next.js server listens on loopback at port 3001. The guides are prerendered. Full-text search uses the live `/docs/search` route, so keep the server running. To preview a production build with a separate local frontend, set `ALBUS_APP_URL=http://127.0.0.1:3000` in `docs/.env.local` before building.

For a shared host, forward both `/docs` and `/docs/*` to the docs service with the path unchanged, including `/docs/_next/` and `/docs/search`. Match these routes before the frontend fallback. Forward `/api/*` to FastAPI. Keep the backend's own Swagger UI on a separate address to avoid a collision on `/docs`.

| Build setting | Development default | Production default |
| --- | --- | --- |
| `ALBUS_APP_URL` | http://127.0.0.1:3000 | Same origin |
| `ALBUS_API_DOCS_URL` | http://127.0.0.1:8000/docs | Chat API reference inside the guide |

These are public navigation destinations. Leave credentials in the backend. Ask Albus opens the existing chat route. It does not index these documents for the model.

## Authoring

Edit the MDX files in `content/docs/` and `content/docs/concepts/`. The two `meta.json` files control sidebar order. Use paths relative to the documentation root, such as `/quickstart`, in MDX links. Next.js applies the public base path. Colours and responsive header styles live in `app/global.css`.

Run `npm run build` after content or dependency changes. Verify the overview, sidebar order, search for “streaming”, and navigation from the final Getting Started page to Architecture.

## Implementation references

The guides describe the Albus backend labelled 0.3.0 in the [repository](https://github.com/tsen09/albus-intelligent-framework) and the supplied React chat adapter. Verify environment names and limits when changing these files.

- [Settings loader](https://github.com/tsen09/albus-intelligent-framework/blob/main/backend/packages/albus-shared/src/albus/shared/config/loader.py)
- [Backend defaults](https://github.com/tsen09/albus-intelligent-framework/blob/main/backend/config/base.toml)
- [Chat endpoints](https://github.com/tsen09/albus-intelligent-framework/blob/main/backend/app/api/v1/chat.py)
- [Conversation agent](https://github.com/tsen09/albus-intelligent-framework/blob/main/backend/packages/albus-harness/src/albus/agents/subagents/conversation_agent/conversation_agent.py)
- [Fumadocs](https://fumadocs.dev/docs)
