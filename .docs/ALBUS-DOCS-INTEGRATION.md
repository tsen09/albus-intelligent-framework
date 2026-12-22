# Connect Albus and Fumadocs

Merge these files into the Albus repository root. This update assumes the Albus 0.3.0 scripts and the assistant-ui frontend from the previous chat update. Keep your existing backend, environment file, shared scripts, and frontend assets. If you have local edits, compare the five replacement files before merging.

- `albus.sh` updates the CLI help.
- `scripts/setup.sh` installs dependencies and builds the frontend and documentation.
- `scripts/run.sh` supervises the API, UI and documentation processes.
- `frontend/src/App.tsx` links Docs and Get started to the new site.
- `frontend/vite.config.ts` forwards the documentation and API paths independently.
- `docs/` contains the full Fumadocs project. Keep `.docs/` separate. Discard any obsolete `docs/frontend.patch` from the standalone archive.

From Bash or WSL at the repository root, with your existing backend environment configured:

```bash
chmod +x albus.sh scripts/setup.sh scripts/run.sh
./albus.sh setup
./albus.sh run
```

Use the URL printed by the launcher. On the default port, follow [Docs](http://127.0.0.1:3000/docs), use Ctrl+K to find Streaming, and click Ask Albus to open the chat. Try [Quickstart](http://127.0.0.1:3000/docs/quickstart) and refresh the page. If a port is occupied, stop the previous process or set a different internal docs port with `ALBUS_DOCS_PORT=3101 ./albus.sh run`.

For documentation editing use `ALBUS_DOCS_MODE=dev ./albus.sh run`. See [docs/README.md](docs/README.md) for deployment and rebuild instructions. This integration runs locally. A deployed Vite build needs equivalent reverse proxy routing.
