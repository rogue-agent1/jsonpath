# jsonpath

Query JSON with dot notation from the command line. Like `jq` but simpler.

One file. Zero deps. Queries JSON.

## Usage

```bash
# Dot notation
echo '{"a":{"b":1}}' | python3 jsonpath.py a.b
# → 1

# Array indexing
echo '{"users":["Alice","Bob"]}' | python3 jsonpath.py 'users[0]'
# → "Alice"

# Wildcard
echo '{"items":[{"id":1},{"id":2}]}' | python3 jsonpath.py 'items[*].id'
# → [1, 2]

# From file
python3 jsonpath.py -f data.json users[0].name

# Modifiers
python3 jsonpath.py -f data.json users --count     # → 2
python3 jsonpath.py -f data.json . --keys           # → ["a", "b"]
python3 jsonpath.py -f data.json name --type         # → string
python3 jsonpath.py -f data.json name -r             # → Alice (no quotes)
```

## Features

- Dot notation: `a.b.c`
- Array indexing: `a[0]`, `a[-1]`
- Wildcards: `a[*].b`
- `--keys`, `--count`, `--type`, `--flatten`, `--raw`, `--compact`

## Requirements

Python 3.8+. No dependencies.

## License

MIT
