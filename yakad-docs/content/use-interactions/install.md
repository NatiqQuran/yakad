# Install Yakad Use Interactions

```bash
npm install @yakad/use-interactions
```

```tsx
import { useOnOutsideClick, useOnSwipe } from "@yakad/use-interactions"
```

Each hook accepts an optional ref. If you omit the ref, the hook creates one and returns it. Attach the returned ref to the target element.

React 19 is a peer dependency.
