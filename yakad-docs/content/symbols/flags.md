# Flags

`Flag` renders a country flag SVG by code.

```tsx
import { Flag } from "@yakad/symbols"

<Flag code="IR" size="medium" />
```

## Props

| Prop | Purpose |
| --- | --- |
| `code` | Flag code. If omitted, the UN flag is used |
| `size` | number or icon size key |
| `svgProps` | Props forwarded to the SVG |

The component looks up `{CODE}Flag` after uppercasing the code and removing hyphens. If the flag is missing, it logs a warning and returns `null`.
