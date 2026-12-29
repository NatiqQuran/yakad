# Install Yakad React Template

Create a new application from the Yakad React Template first:

```bash
node ./yakad-template/cli/create.mjs my-app
cd my-app
npm install
npm run dev
```

Run the create command from the root of the Yakad repository. The CLI copies `yakad-template/yrt` into `my-app` and skips `node_modules` and `dist`.

## Prerequisites

- Node.js 20.19 or newer, or 22.12 or newer
- npm 10 or newer

## What `npm install` includes

The copied project already contains:

- Vite, React 19, and TypeScript configuration
- ESLint
- Prettier (`.prettierrc.json` with `tabWidth: 4`)
- `@yakad/ui`
- The Yakad logo, header, and starter page

## After install

```bash
npm run dev
npm run build
npm run preview
npm run lint
npm run typecheck
npm run format
npm run format:check
```

Vite prints the local URL, usually `http://localhost:5173`. The first screen shows the Yakad logo and the project header.

Next: [Getting Started](https://docs.yakad.natiq.net/docs/template/getting-started) and [Fonts](https://docs.yakad.natiq.net/docs/fonts/install).

## Manual copy

If you prefer not to use the CLI:

```bash
cp -R ./yakad-template/yrt my-app
cd my-app
npm install
npm run dev
```

Do not copy `node_modules` or `dist`.
