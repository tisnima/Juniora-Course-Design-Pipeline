---
type: llm
weight: 1
---

The answer gives `data` as an object with a `fa` key whose value is a JSON-encoded string.
Inside that string, `answers` is an index→true map with the correct index, i.e. {"0": true},
NOT an array like [0]. It contains the three choices in order. Bonus, not required: it warns
that an array makes the site mark the first choice correct.
