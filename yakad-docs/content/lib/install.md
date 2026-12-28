# Install Yakad Lib

```bash
npm install @yakad/lib
```

`@yakad/lib` requires React 19 as a peer dependency.

```tsx
import {
    createCookiesContext,
    createLocalStorageContext,
    filterArrayBySearch,
    langName,
    getCountryByAlpha2Code,
} from "@yakad/lib"
```

The package exports cookie and localStorage React contexts, search helpers, language names, and country lookup.
