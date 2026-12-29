# Prettier

Yakad uses Prettier. The React template installs Prettier and ships a config that matches the Yakad repository.

## Config

`.prettierrc.json`:

```json
{
    "tabWidth": 4
}
```

`.prettierignore` excludes `dist`, `node_modules`, and `package-lock.json`.

## Commands

```bash
npm run format
npm run format:check
```

`format` writes changes. `format:check` fails when a file is not formatted.

Prettier is a development dependency in `package.json`. `npm install` installs it with the rest of the template.
