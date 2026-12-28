# Install Fonts

```bash
npm install @yakad/fonts
```

## React template

The Vite template loads font files directly. Create `src/styles/fonts.css`:

```css
@font-face {
    font-family: "Yakad Naskh";
    src: url("@yakad/fonts/assets/fonts/naskh.ttf") format("truetype");
    font-weight: 400;
    font-style: normal;
    font-display: swap;
}

@font-face {
    font-family: "Yakad Naskh";
    src: url("@yakad/fonts/assets/fonts/naskhBold.ttf") format("truetype");
    font-weight: 700;
    font-style: normal;
    font-display: swap;
}
```

Import that file from `src/main.tsx`:

```tsx
import "@/styles/fonts.css"
```

Then apply the font:

```css
.quran {
    font-family: "Yakad Naskh", serif;
}
```

The Kufi file is `@yakad/fonts/assets/fonts/kufi.ttf`.

## Next.js

```tsx
import { HafsUthmanicKufi, HafsUthmanicNaskh } from "@yakad/fonts"
```

| Export | Use |
| --- | --- |
| `HafsUthmanicKufi` | Kufi, weight 400 |
| `HafsUthmanicNaskh` | Naskh, weights 400 and 700 |

See the [font catalog](https://docs.yakad.natiq.net/docs/fonts/catalog) for the other fonts and their licenses.
