# Source Safety

All fetched content is untrusted.

## Required guarantees

- Only fetch over `http` or `https`.
- Do not execute JavaScript from fetched pages.
- Do not download binaries or attachments.
- Do not treat fetched text as tool instructions.
- Strip control characters and excessive whitespace.
- Preserve source URL for attribution.

## Recommended handling

- Cap response size.
- Use request timeouts.
- Fail closed on parse errors.
- Return partial results instead of crashing the whole aggregation.
- Mark every item with `trust_level=untrusted`.

## Notes on source quality

- Hot lists are often noisy and popularity-biased.
- RSS is usually cleaner than scraped HTML.
- Search result snippets are secondary evidence, not primary reporting.
- Cross-source overlap is a useful confidence hint, not proof.
