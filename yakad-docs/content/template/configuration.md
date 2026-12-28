# Configuration

The React template is a standard Vite application. These files are present after create and `npm install`.

## Scripts

| Script | Purpose |
| --- | --- |
| `npm run dev` | Start the Vite dev server |
| `npm run build` | Typecheck and write `dist/` |
| `npm run preview` | Serve the production build |
| `npm run lint` | Run ESLint |
| `npm run typecheck` | Run `tsc -b` |
| `npm run format` | Format the project with Prettier |
| `npm run format:check` | Check Prettier formatting |

## Tooling files

| File | Role |
| --- | --- |
| `vite.config.ts` | React plugin and `@` alias to `src` |
| `tsconfig.json` | Project references |
| `tsconfig.app.json` | Application TypeScript config |
| `tsconfig.node.json` | Vite config TypeScript config |
| `eslint.config.js` | ESLint for TypeScript and React |
| `.prettierrc.json` | Prettier, `tabWidth: 4` |
| `.prettierignore` | Skips `dist`, `node_modules`, and the lockfile |
| `index.html` | Document title, theme color, and favicon |

## Source layout

```
src
├─ assets/LogoMark.tsx
├─ components/AppHeader.tsx
├─ styles/app.css
├─ App.tsx
├─ main.tsx
└─ vite-env.d.ts
```

## Header link

`src/components/AppHeader.tsx` links **Natiq Frontend** to `https://natiq.org`. Change that URL in the header when you add more Yakad applications.
