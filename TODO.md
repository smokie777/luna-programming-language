# TODO

- combining programs
- multiplying programs
- function doc highlights
- help method?
- better language error handling - implement stack trace, etc.
- allow evaluation in first item of accessor path instead of always treating it as a key on global state
- importing modules like "http" to avoid namespace pollution with excessive builtin names
- extend httpserver to also handle non json read and response
- add testing for http builtins
- implement file writes
- fix "Imports inside imported functions resolve against the wrong directory"
- implement more import tests:
    - Imports inside imported functions.
    - Circular dependencies spanning parent directories.
- implement luna code error handling: try/except, etc.
- allow printing multiple colors using print()
- refactor parse_map, parse_switch to have parse_map_entry, parse_switch_entry, then pass those into parse_comma_sep_seq() to complete the refactor