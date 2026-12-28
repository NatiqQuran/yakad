# Search helpers

`@yakad/lib` includes string normalization and array search used by Yakad applications.

## String helpers

| Export | Purpose |
| --- | --- |
| `arabicDigitsToEnglish` | Converts Persian and Arabic digits to English digits |
| `removeArabicDiacritics` | Removes Arabic diacritics |
| `normalizeForSearch` | Lowercases, normalizes Arabic/Persian letters, strips diacritics, and converts digits |
| `levenshteinDistance` | Edit distance between two strings |
| `getMaxDistance` | Allowed typo distance: 0 for length ≤ 2, 1 for length ≤ 5, otherwise 2 |
| `isSimilarWord` | Exact match for short words, substring match, or Levenshtein match |
| `isSmartTextMatch` | Matches a query against text after normalization |

## Array search

```tsx
import { filterArrayBySearch } from "@yakad/lib"

const results = filterArrayBySearch(items, query, ["id"])
```

`filterArrayBySearch(data, searchValue, ignoredKeys?)`:

- Returns `data` when the query is empty after trim
- Returns `[]` when the query has no searchable letters or numbers
- Searches strings, finite numbers, arrays, and object properties
- Skips keys listed in `ignoredKeys`
- Avoids circular references
- Logs search errors and returns `[]` or skips the failing item

`normalizeAndCheck` is the recursive matcher used by `filterArrayBySearch`.
