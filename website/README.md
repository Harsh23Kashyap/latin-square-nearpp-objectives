# website

Static site built with Vite and TypeScript. Claim sentences are inserted from `../claims.json` at build time; numbers in the bench come from `public/data.json`, which `build/project_data.py` writes from the validated run.

```
npm ci
npm run build     # project_data.py, then vite build into dist/
npm run check     # build/check_projection.py: recomputes every pair from the receipts
npm run preview   # serves dist/ on 127.0.0.1
```

- `SITE_BASE`: the path the host serves the site under (default `./`); set it before `npm run build`.
- `tools/check_export.py <export.json>`: checks an exported pair's provenance and rebuilds its squares.
- `UI-SPEC.md`, `palette.json`, `design-entry.json`: the design record. `UNSLOP_REVIEW.md`: the design review.
