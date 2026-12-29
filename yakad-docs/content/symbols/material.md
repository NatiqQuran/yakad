# Material

`Material` renders a Material Symbols ligature.

```tsx
import { Material } from "@yakad/symbols"

<Material icon="settings" />
<Material icon="home" filled type="round" size="large" />
```

## Props

| Prop | Default | Values |
| --- | --- | --- |
| `icon` | required | Material icon name |
| `filled` | `false` | Fill axis `0` or `1` |
| `type` | `"outlined"` | `"outlined"`, `"round"`, `"sharp"` |
| `size` | `"medium"` | number or `extraSmall` 16, `small` 20, `medium` 24, `large` 40, `extraLarge` 48 |
| `mirror` | omitted | `"horizontal"`, `"vertical"`, `"diagonal"` |
| `weight` | `400` | `100`–`700` |
| `grade` | `"medium"` | `"low"` -25, `"medium"` 0, `"high"` 150 |
| `opticalSize` | nearest of 20, 24, 40, 48 | `20`, `24`, `40`, `48` |

The component renders a `span` and forwards extra HTML attributes.
