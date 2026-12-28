# Symbols and Spinner

## Symbol

`Symbol` is the default export of the `Symbol` module. The package `main` entry is `dist/index.js`, and that index uses `export *`, which does not re-export the default. Import the module path that exists in the published package:

```tsx
import Symbol from "@yakad/symbols/dist/Symbol"

<Symbol icon="MakkahOutlined" />
<Symbol icon="MadinehOutlined" filled size="large" />
```

Supported `icon` values:

- `MakkahOutlined`
- `MadinehOutlined`

`filled` selects the filled drawing. `size` accepts a number or an icon size key.

## Spinner

```tsx
import { Spinner } from "@yakad/symbols"

<Spinner size="medium" variant="dots" />
```

| Prop | Default | Values |
| --- | --- | --- |
| `size` | `"medium"` | icon size keys |
| `variant` | `"dots"` | `"scaleOut"`, `"dots"`, `"spinner"` |
