# TODO

## high priority
- fix imported function scoping
- better error reporting (some form of stack trace?)

## medium priority
- json parse/stringify
- date/time
- env vars
- file read/writes

## low priority
- combining programs
- multiplying programs
- database integration
- function doc highlights
- help method?
- allow evaluation in first item of accessor path instead of always treating it as a key on global state
- importing modules like "http" to avoid namespace pollution with excessive builtin names
- extend httpserver to also handle non json read and response
- add testing for http builtins
- fix "Imports inside imported functions resolve against the wrong directory"
- implement more import tests:
    - Imports inside imported functions.
    - Circular dependencies spanning parent directories.
- allow printing multiple colors using print()
- add error objects in luna code
- override __str__ on all expressions, as luna allows storing AST nodes in variables

## ai-generated builtin ideas
| Category | Suggested built-ins |
|---|---|
| Strings | split, join, startswith, endswith |
| Lists | sort, reverse, unique, range |
| Maps | get with default, merge |
| JSON | jsonparse, jsonstringify |
| Files | readfile, writefile, appendfile, fileexists |
| Time | now, timestamp, sleep |
| Randomness | random, randomint, uuid |
| Configuration | getenv |
| Type checking | ismap, isvoid, isfunction |
| Numbers | floor, ceil, abs |
| HTTP client | Custom headers, non-JSON responses |
