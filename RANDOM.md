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
- improve the space complexity of get_import_paths()

# IMPORTS

use cases for import system:

1. if i have a file of 10 helper functions, i should be able to import two of them into some other file and use it

invariants:

1. imports are allowed anywhere in evaluation. an import is an ast node.
2. imports will be relative. each file should be runnable as a standalone file with valid imports.

when the evaluator encounters an import (from folder1/folder2/filename import identifier1, identifier2):

1. verify the file path is correct and leads to a luna file
2. tokenize, parse, and evaluate filename using a fresh import env
3. check the import env for the presence of identifier1, identifier2
4. set identifier1, identifier2 in current runtime env to be the matching runtime values in the import env
5. done

todo:

1. move lib imports to somewhere where imports can use it
2. import a path system, file reading system
3. figure out a way to import luna library functions
4. prevent circular import
5. optimize imports such that any one imported file is only evaluated once

questions:

- what should be importable? all variable definitions?
  - any variable set at top level in the runtime env is importable
- should imports not at top level be allowed?
  - yes. import is ast node, so it can exist anywhere
- when are imports parsed, tokenized, interpreted?
  - interpreted in luna_eval
- if a variable is imported, is it the same variable by reference in both files?
  - yes. imports create a new runtime env, creating objects in python memory, and importing will get the pre-existing object from that env by memory.
- what exactly is imported? characters? tokens? ast? runtime values?
  - runtime values are imported.
- how can circular imports be detected? should they be allowed? if so, how can they be resolved?
  - circular imports will not be allowed. Env will gain a new prop to track what files are currently running. if a file tries to import from a file that is already existing, an error is thrown.
- how should file paths across folders in all sorts of directions be handled?
  - relative imports will start their path seeking from the file currently being run.
- should wildcard imports be allowed? what about importing one item only?
  - this implementation allows for wildcard imports with ease, as it is just getting all values in import env. wildcard imports will be allowed, but it should be discouraged in docs somewhere. importing one item should be the standard.
