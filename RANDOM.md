# RANDOM

This file is for writing down various informal thoughts

TODO:

- combining programs
- multiplying programs
- function doc highlights
- help method?
- better error handling - implement stack trace, etc.
- handle parse comma after last item in comma-separated seq
- allow evaluation in first item of accessor path instead of always treating it as a key on global state
- importing modules like "http" to avoid namespace pollution with excessive builtin names
- expr chain helpers like Sum don't work if l is AccessorGet, only works if L is already evaluated to a list
- extend httpserver to also handle non json read and response
- add testing for http builtins
- optimize imports such that any one imported file is only evaluated once
    - note that this will also mean that multiple imports will share the same imported object in memory. need to decide if i want this. or we could deepclone imported obj as well maybe. 
- implement file writes
- fix "Imports inside imported functions resolve against the wrong directory"
- implement more import tests:
    - Imports inside imported functions.
    - Circular dependencies spanning parent directories.
    - Importing a nonexistent variable from an existing file.
    - Standard library imports through a clean package installation.
    - Repeated imports involving mutable state and side effects.
    - Diamond-shaped dependency graphs.
