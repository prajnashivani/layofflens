# LayoffLens Dashboard

React + Vite + TypeScript. Feature folders are self-contained; the only backend coupling is `shared/contracts/openapi.yaml`.

```bash
npm install
npm run dev      # http://localhost:5173
npm run build
npm run lint
```

API proxy: Vite dev server proxies `/v1` and `/health` to `http://localhost:8000`.
