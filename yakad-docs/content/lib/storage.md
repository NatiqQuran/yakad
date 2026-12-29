# Local storage context

`createLocalStorageContext` stores a JSON object in `localStorage` and exposes it as a React context.

```tsx
import { createLocalStorageContext } from "@yakad/lib"

type Preferences = {
    density: "comfortable" | "compact"
}

export const [PreferencesProvider, usePreferences] = createLocalStorageContext<Preferences>(
    "preferences",
    { density: "comfortable" },
)
```

## Behavior

- Reads and writes `localStorage` with the given key
- Falls back to `defaultValue` when storage is missing, empty, or invalid
- Listens for the `storage` event so other tabs stay in sync
- Server render returns `defaultValue`
- The hook throws if it is used outside the provider

The returned tuple is `[Provider, useValue]`. `useValue` returns `[state, setState]`.
