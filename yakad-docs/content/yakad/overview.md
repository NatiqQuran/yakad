# Yakad

Yakad is a React component library and utilities monorepo maintained by Natiq.

Repository: [https://github.com/natiq-foundation/yakad](https://github.com/natiq-foundation/yakad)

## Packages

| Package | Path | Purpose |
| --- | --- | --- |
| Yakad Template | `yakad-template/yrt` | Vite + React application template |
| `@yakad/lib` | `packages/lib` | Contexts, search helpers, language and country data |
| `@yakad/ui` | `packages/ui` | Material 3 UI components and layout |
| `@yakad/symbols` | `packages/symbols` | Material Symbols, flags, and Yakad symbols |
| `@yakad/fonts` | `packages/fonts` | Quran fonts for Next.js |
| `@yakad/sync` | `packages/sync` | Git template file synchronization |
| `@yakad/use-interactions` | `packages/use-interactions` | Pointer, touch, and visibility hooks |

Yakad Docs is the documentation website in `yakad-docs`.

## Clone and install

```bash
git clone https://github.com/natiq-foundation/yakad.git
cd yakad
npm install
```

Root scripts:

```bash
npm run build
npm run lint
npm run typecheck
npm test
```

Package workspaces currently live under `packages/*`.
