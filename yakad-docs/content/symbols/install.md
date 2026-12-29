# Install Yakad Symbols

```bash
npm install @yakad/symbols
```

```tsx
import { Material, Flag, Spinner } from "@yakad/symbols"
import Symbol from "@yakad/symbols/dist/Symbol"
```

The package root re-exports `Material`, `Flag`, `Spinner`, and icon types with `export *`. `Symbol` is a default export of the `Symbol` module, so import it from `@yakad/symbols/dist/Symbol`.

`Material` loads outlined, rounded, and sharp Material Symbols CSS from the `material-symbols` dependency.
