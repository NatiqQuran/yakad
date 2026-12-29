# Language and country data

## Language names

```tsx
import { langName, langNameInEnglish, type LangCodeType } from "@yakad/lib"

langName("fa")
langNameInEnglish("fa")
```

`LangCodeType` is a union of ISO 639-1 codes. `langName` returns the original language name. `langNameInEnglish` returns the English name.

## Countries

```tsx
import {
    Country,
    getCountries,
    getCountryByAlpha2Code,
    getCountryByAlpha3Code,
    getCountryByDialingCode,
} from "@yakad/lib"

const iran = getCountryByAlpha2Code("IR")
```

Each country has `name`, `alpha2Code`, `alpha3Code`, `dialingCode`, and `dialingCodePrimary`.

- `new Country(value)` and `getCountryByAlpha2Code` look up an alpha-2 code
- `Country.fromAlpha3Code` and `getCountryByAlpha3Code` look up an alpha-3 code
- `getCountryByDialingCode` returns the country whose `dialingCodePrimary` is true
- `getCountries()` returns every country as a `Country` instance

Lookups throw if the value is not found.
