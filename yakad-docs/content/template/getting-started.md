# Getting Started

Yakad React Template (`yrt`) is a Vite + React starter. After `npm install` and `npm run dev`, the app shows:

- A header with the Yakad logo on the left
- A **Natiq Frontend** button on the right that opens [https://natiq.org](https://natiq.org)
- The Yakad logo in the center of the page

That starter screen is the whole UI for now. Add pages and components with Yakad UI after the first run.

## Entry points

- `src/main.tsx` imports `@yakad/ui/styles.css` and mounts `App`
- `src/App.tsx` mounts `YakadThemeHead`, `ThemeProvider`, and `PageShell`
- `src/components/AppHeader.tsx` renders the header
- `src/assets/LogoMark.tsx` renders the Yakad logo

## Theme

The template seeds Yakad color generation with `#2865F3`, the blue from the Yakad logo.

```tsx
<YakadThemeHead colorScheme="expressive" defaultTheme="system" seedColor="#2865F3" />
<ThemeProvider defaultTheme="system" colorScheme="expressive" seedColor="#2865F3">
```

## Yakad UI

Import layout and typography from `@yakad/ui`. Import interactive controls and `ThemeProvider` from `@yakad/ui/client`. Import the stylesheet once in `src/main.tsx`.

Font setup: [https://docs.yakad.natiq.net/docs/fonts/install](https://docs.yakad.natiq.net/docs/fonts/install)

Official Yakad repository: [https://github.com/natiq-foundation/yakad](https://github.com/natiq-foundation/yakad)
