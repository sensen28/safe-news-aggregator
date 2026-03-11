# Source Adapter Contract

Each adapter should expose a `fetch(limit=10, topic=None, **kwargs)` function returning a list of normalized items.

## Normalized item shape

```python
{
  'id': 'stable-id',
  'source': 'hn',
  'title': 'Item title',
  'url': 'https://...',
  'summary': 'Short snippet or description',
  'published_at': '2026-03-12T00:00:00Z',
  'author': 'optional',
  'tags': ['optional'],
  'language': 'en',
  'trust_level': 'untrusted',
  'popularity_hint': 123,
}
```

## Rules

- Always return normalized dictionaries.
- Keep parsing inside the adapter.
- Do not format final user-facing text in adapters.
- On failure, raise a clear exception or return an empty list.
- Use conservative timeouts.
