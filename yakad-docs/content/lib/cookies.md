# Cookie context

`createCookiesContext` stores a JSON object in a cookie and exposes it as a React context.

```tsx
import { createCookiesContext } from "@yakad/lib"

type Settings = {
    themeMode: "system" | "light" | "dark"
}

export const [SettingsProvider, useSettings] = createCookiesContext<Settings>(
    "settings",
    { themeMode: "system" },
    "/",
    ".example.org",
)
```

## Arguments

| Argument | Default | Purpose |
| --- | --- | --- |
| `cookieKey` | required | Cookie name |
| `defaultValue` | required | Object used when the cookie is missing or invalid |
| `path` | `"/"` | Cookie path |
| `domain` | omitted | Optional cookie domain |

## Behavior

- Values are JSON-encoded and URI-encoded
- `Secure` is set on HTTPS
- `SameSite` is `Lax`
- `maxAgeDays` is 365
- Invalid stored values fall back through `validateStoredValue`
- Server render returns `defaultValue`
- The hook throws if it is used outside the provider

The returned tuple is `[Provider, useValue]`. `useValue` returns `[state, setState]`, the same shape as `useState`.
