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
- replace requests with urllib in http builtins
- importing modules like "http" to avoid namespace pollution with excessive builtin names
- expr chain helpers like Sum don't work if l is AccessorGet, only works if L is already evaluated to a list
- extend httpserver to also handle non json read and response
- add testing for http builtins