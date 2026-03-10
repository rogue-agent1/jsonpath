#!/usr/bin/env python3
"""jsonpath - Query JSON with dot notation from the command line.

One file. Zero deps. Like jq but simpler.

Usage:
  echo '{"a":{"b":1}}' | jsonpath.py a.b          → 1
  jsonpath.py -f data.json users[0].name           → "Alice"
  jsonpath.py -f data.json 'items[*].id'           → [1, 2, 3]
  jsonpath.py -f data.json . --keys                → ["a", "b"]
  jsonpath.py -f data.json users --count            → 3
"""

import argparse
import json
import re
import sys


def parse_path(path: str) -> list:
    """Parse dot notation path into segments.
    
    Supports: a.b.c, a[0], a[*], a[-1], a.b[0].c
    """
    if path in ('.', ''):
        return []
    
    segments = []
    # Tokenize: split on dots, handle brackets
    tokens = re.split(r'\.(?![^\[]*\])', path)
    for token in tokens:
        if not token:
            continue
        # Check for bracket notation: key[0] or key[*]
        m = re.match(r'^([^\[]*)((?:\[[^\]]*\])*)$', token)
        if m:
            key, brackets = m.group(1), m.group(2)
            if key:
                segments.append(key)
            if brackets:
                for idx in re.findall(r'\[([^\]]*)\]', brackets):
                    if idx == '*':
                        segments.append('*')
                    elif idx.lstrip('-').isdigit():
                        segments.append(int(idx))
                    else:
                        segments.append(idx)
    return segments


def resolve(data, segments: list):
    """Resolve a path against data. Returns (value, found)."""
    current = data
    for i, seg in enumerate(segments):
        if seg == '*':
            # Wildcard — apply remaining path to each element
            remaining = segments[i + 1:]
            if isinstance(current, list):
                results = []
                for item in current:
                    val, ok = resolve(item, remaining)
                    if ok:
                        results.append(val)
                return results, True
            elif isinstance(current, dict):
                results = []
                for v in current.values():
                    val, ok = resolve(v, remaining)
                    if ok:
                        results.append(val)
                return results, True
            return None, False
        elif isinstance(seg, int):
            if isinstance(current, list):
                try:
                    current = current[seg]
                except IndexError:
                    return None, False
            else:
                return None, False
        elif isinstance(current, dict):
            if seg in current:
                current = current[seg]
            else:
                return None, False
        else:
            return None, False
    return current, True


def format_output(value, compact: bool = False, raw: bool = False) -> str:
    """Format value for output."""
    if raw and isinstance(value, str):
        return value
    if compact:
        return json.dumps(value, separators=(',', ':'), ensure_ascii=False)
    return json.dumps(value, indent=2, ensure_ascii=False)


def main():
    parser = argparse.ArgumentParser(description="Query JSON with dot notation")
    parser.add_argument("path", nargs="?", default=".", help="Dot-notation path (e.g. a.b[0].c)")
    parser.add_argument("-f", "--file", help="JSON file (default: stdin)")
    parser.add_argument("-c", "--compact", action="store_true", help="Compact output")
    parser.add_argument("-r", "--raw", action="store_true", help="Raw string output (no quotes)")
    parser.add_argument("--keys", action="store_true", help="List keys of object")
    parser.add_argument("--count", action="store_true", help="Count elements")
    parser.add_argument("--type", action="store_true", help="Show type of value")
    parser.add_argument("--flatten", action="store_true", help="Flatten nested arrays")

    args = parser.parse_args()

    # Read input
    try:
        if args.file:
            with open(args.file) as f:
                data = json.load(f)
        else:
            if sys.stdin.isatty():
                print("Error: no input (pipe JSON or use -f)", file=sys.stderr)
                return 1
            data = json.load(sys.stdin)
    except json.JSONDecodeError as e:
        print(f"Error: invalid JSON: {e}", file=sys.stderr)
        return 1
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    # Resolve path
    segments = parse_path(args.path)
    value, found = resolve(data, segments)

    if not found:
        print(f"Error: path '{args.path}' not found", file=sys.stderr)
        return 1

    # Apply modifiers
    if args.keys:
        if isinstance(value, dict):
            value = sorted(value.keys())
        else:
            print("Error: --keys requires an object", file=sys.stderr)
            return 1

    if args.count:
        if isinstance(value, (list, dict)):
            print(len(value))
        elif isinstance(value, str):
            print(len(value))
        else:
            print(1)
        return 0

    if args.type:
        type_map = {dict: "object", list: "array", str: "string",
                    int: "number", float: "number", bool: "boolean", type(None): "null"}
        print(type_map.get(type(value), type(value).__name__))
        return 0

    if args.flatten and isinstance(value, list):
        flat = []
        def _flatten(v):
            if isinstance(v, list):
                for item in v:
                    _flatten(item)
            else:
                flat.append(v)
        _flatten(value)
        value = flat

    print(format_output(value, compact=args.compact, raw=args.raw))
    return 0


if __name__ == "__main__":
    sys.exit(main())
