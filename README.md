# INTRODUCTION

Luna is an experiment into building a small programming language!

It is a tokenizer + parser + interpreter system implemented in Python.

The purpose for Luna's existence is to be a fun, lightweight programming language with cool behaviors that can be used to write real programs!

# THE LUNA MANIFESTO (WIP)

1. Intuitive is good.
2. Clarity is good.
3. Imperative programming paradigm and state mutations are great!

# OPERATOR PRECEDENCE, KEYWORDS, AND SYNTAX

Operator Precedence (all operators have left-to-right associativity):

```
HIGHEST PRECEDENCE
()                  grouping
\                   accessor
()                  invocation
-                   inverse
^                   exponent
*, /, %             multiplication, division, remainder
+, -                addition, subtraction
>, <, >=, <=, =, != equality, inequality
&                   and
|                   or
>>, !>              ternary
??                  void coalescing
!?                  error coalescing (try/catch)
LOWEST PRECEDENCE
```

Reserved keywords:

```
true                boolean true
false               boolean false
void                an object that indicates nothingness
->, =>              local/global variable assignment
<>                  freeze
if, else            if/else statement
loop                loop definition
continue            loop continue
break               loop break
function, f         function definition
return              function return
switch              switch definition
map                 map definition (key-value pair collection)
unit                unit definition (class/struct)
```

Commonly used syntax:

```
{}                  program definition
()                  grouping or invocation
[]                  list definition
``                  key-value pair body definition
\n                  a newline indicates the end of a complete expression.
                    newlines in an incomplete expression are ignored.
```

# TYPE SYSTEM

Luna is dynamically typed. Value types can be one of the following:

```
string
boolean
number
list
map
blueprint
unit
void
function
builtinfunction
ast
```

Primitive types are hierarchical:

```
HIGHEST
list
string
number
boolean
LOWEST
```

In operations between incompatible types, lower types may be coerced into higher types where appropriate. While builtin functions are provided to convert between primitive types, implicit type coercion into lower types is avoided.

Values with primitive types can be defined as follows:

```
true     # boolean true
false    # boolean false
void     # nothingness
123      # a number
123.4    # a number
'abc'    # a string
"abc"    # a string
[1,2,3]  # a list of numbers
```

There is one falsey value for each primitive type: `[]`, `""`, `0`, `false`.

`void` is neither falsey nor truthy; it is an object that represents nothingness.

In the runtime, a `type()` builtin function is available to evaluate an expression and return a string describing the type of the evaluated value. 

At the interpreter level, type checking is handled using Python type matching.

# POLYMORPHISM

Cross-type operations are allowed whenever intuitive and clear, and will respect the type hierarchy. Each operation is responsible for determining which cross-type interactions are allowed, and when type coercion is appropriate.

Operations evaluate from left-to-right, are left-associative, and short-circuit whenever possible.

Operations are designed with reversability in mind. For example, Plus can be reversed with Minus, and Times can be reversed with Divide.

While exotic cross-type operations are not the main focus of the language, some unconventional ones are allowed:

Addition/Subtraction of strings and lists is concatenation and inverse concatenation (removing a matching sequence from the end):  
`true + 1 + 1 + 'ue' = '3ue'`  
`true - 'ue' = 'tr'`

Multiplication/Division of strings and lists is sequence repetition:  
`'ab' * 2 = 'abab'`  
`'abab' / 2 = 'ab'`  
`'abab' / 'ab = 2`  
`'abab' / 2 = 'ab'`

Multiplying and dividing strings and lists by negative numbers creates their 'inverse': a reversed sequence!  
`'abab' * -2 = 'baba'`  
`'baba' / -2 = 'ab'`  
`'baba' / 'ab' = -2`

# VARIABLES, ACCESSORS

A variable can be set using `->` or `=>`.

- Local variable set `->` only sets the variable inside the current scope.
- Global variable set `=>` searches the current scope and all parent scopes for the variable, and sets the first that it finds. If no matches were found, it sets the variable at the top-most scope.
- Variable access will search in the current scope first, then in parent scopes.
- A variable name must start with a letter or underscore, and only contain letters, numbers, and underscores.

```
-> var_1 1
-> var_2 2
-> update_vars f(){
  -> var_1 99
  => var_2 99
}
update_vars()
print(var_1) # 1
print(var_2) # 99
```

# CONDITIONALS: IF-THEN-ELSE, TERNARY

An If-Then-Else construct can be created using the `if` and `else` keywords. The `else` block is optional.

`if(condition)Program else Program`

Examples:

```
if (1+1=2) {
  print(true)
}
```

```
if (1+1=3) {
  print(true)
} else {
  print(false)
}
```

If-Then-Else can also be constructed using ternary operators `>>` and `!>`. The expression after `>>` is the true branch, and the expression after `!>` is the false branch. Ternary operators are not usable as standalones - they can only be used in a ternary expression.

```
print(3 = 3 >> "equal" !> "not equal") # "equal"
print(3 = 4 >> "equal" !> "not equal") # "not equal"
```

# CONDITIONALS: SWITCH

A Switch can be written using the `switch` keyword, and backticks to define the switch body.

```
switch(condition)`
  case1: branch1,
  case2: branch2,
  _: defaultbranch
  ...
`
```

At runtime, `condition` will be evaluated, then the cases will be evaluated from top to bottom until a match is found. Then, the matching case's branch will be evaluated. Unreached cases and branches will not be evaluated. A default case `_` may optionally be provided; as soon as it is reached, the default branch executes. If no matching case is found, the switch returns `false`. Individual switch cases and branches can be composed using expressions.

Note that the switch body is indicated with backticks, rather than any other grouping syntax, as a switch body has unique syntax and behavior. Switch cases are separated from branches by colons `:`, and different case-branch pairs are separated by commas `,`.

```
-> result switch(3+4)`
  6: 'six',
  7: 'seven'
`
print(result) # 'seven'
```

```
-> result switch(3+4)`
  6: 'six',
  _: 'default_value'
`
print(result) # 'default_value'
```

```
-> result switch(3+4)`
  6: 'six'
`
print(result) # false
```

# MAPS

A Map is a mapping of keys to values. Both hashable and unhashable values can be used as keys and values!

```
map`
  key1: value1,
  key2: value2,
`
```

Backslash `\`, the accessor operator, can be used to access and update nested variables in maps (and also other data structures like lists as well). Accessor terms enclosed in parentheses `()` will be evaluated as an expression. Accessor terms not enclosed in `()` will be treated as a string identifier names.

```
-> my_map map`'key':'value'`
-> my_list [1,2,3]
-> my_nested_list [1,[2,[3]]]
print(my_map\key) # 'value'
print(my_list\(1)) # 2
print(my_nested_list\(1)\(1)\(0)) # 3

-> my_map_with_non_hashable_key map``
-> my_map_with_non_hashable_key\(my_nested_list) 'my_value'
print(my_map_with_non_hashable_key\([1,[2,[3]]])) # 'my_value'
```

Note: map lookup for unhashable keys is O(n) as those are implemented as an associative array of pairs, but map lookup for hashable keys is O(1) as those are implemented as a python dict.

# PROGRAMS

The fundamental representation of a sequence of Expressions is a Program, represented by a sequence of expressions inside curly braces `{}` separated by newlines `\n`. A Program will evaluate to the last expression in the sequence, unless the Program is a Function Body and `return` is used. A `.luna` file in its entirety is a Program, even if `{}` are not explicitly written. Examples of Programs:

```
# A .luna file in its entirety is a Program.
1
2
3
```

```
# Programs can be evaluated and assigned to variables.
-> x {
  1
  2
  3
}
print(x) # prints 3
```

```
# Function body is a Program. Function bodies will not be evaluated until invoked.
f(){
  1
  2
  3
}
```

# LOOPS

A loop can be created using the `loop` keyword:

`loop(iterable:number|boolean|list|string, iterator, index)Program`

A loop will create a singular new scope that will be reused across all iterations. To modify variables in the outer scope, global variable set `=>` can be used. 

Identifier names for `iterator` and `index` are optional. If provided, the loop will set those variables on the loop scope at the start of each iteration.

If iterable is a Number, repeats the loop number times

```
loop(3){print(0)}
# prints 0 0 0
```

If iterable is a boolean True, that is an infinite loop! If iterable is boolean False, nothing will happen.

```
loop(True, item, idx){print(idx)}
# prints 0 1 2...inf
```

If iterable is a List or String, iterates over each item

```
loop(['a', 'b', 'c'], item, idx){print(item + idx)}
# prints 'a0' 'b1' 'c2'
```

```
loop('abc', item, idx){print(item + idx)}
# prints 'a0' 'b1' 'c2'
```

A few loop keywords are supported as well:  
`break` breaks out of the current loop iteration  
`continue` continues to the next loop iteration

```
loop('abc', item, idx){
  print(item + idx)
  break
}
# prints 'a0'
```

```
loop('abc', item, idx){
  print(item + idx)
  continue
  print('not reached')
}
# prints 'a0' 'b1' 'c2'
```

A few noteworthy function-loop interactions:

- `return` from a loop inside a function will immediately return from that function.
- `break` or `continue` inside a function but not inside a loop is invalid
- `break`, `continue`, or `return` from not inside a loop or function is invalid

# FUNCTIONS, SCOPES

Functions are defined using the `function` keyword, a comma-separated sequence of params, and a Program.

`function(params)Program`

Each function invocation creates a new dynamic scope, which holds local variable definitions and other scope-related information.

```
-> my_func function(a, b){
  a + b
}
print(my_func(1, 2)) # prints 3
```

The `return` keyword is used to return from a function invocation, with or without a return expression. If `return` is not provided, the evaluation of the last expression in the function body will be returned.

# INVOCATIONS

Invocations, indicated with `()`, serve two purposes:

1. Invoke Functions and other invokables, causing them to evaluate, with or without arguments.
2. Evaluate any Frozen expression

```
-> a print(1)
-> b <>Print(2)
-> c print(3)
b()
# prints 1, 3, 2
```

Invoking a non-invokable, non-frozen expression is allowed - the expression will simply be evaluated normally.

One eventual goal is to implement composable Programs - for example, combining two Programs by concatenating their lists of expressions.

# UNITS, BLUEPRINTS

A Unit, Luna's equivalent of a "class", is a data structure that encapsulates data, functions, types, inheritance, and function bindings.

A Unit is constructed by invoking a Blueprint, which describes which properties are allowed on the Unit. Blueprints may inherit from other blueprints.

A Unit will have all, and only, properties listed on the Blueprint and its inheritances. A Unit may not delete its properties.

Make a Blueprint with: `blueprint(name:string, parent:blueprint|void, map:map)`

Make a Unit with: `blueprint_instance(map:map)`

```
-> bug blueprint(
  "bug", void, map`
    'is_bug':true,
    'name':void
  `
)
-> silverfish blueprint(
  "silverfish", bug, map`
    'food':0,
    'eat_food':f(){=> food food + 1}
  `
)
-> bob silverfish(map`
  'name':'bob'
`)
print(bob\is_bug) # true
print(bob\name) # 'bob'
print(bob\food) # 0
bob\eat_food()
print(bob\food) # 1
print(isinstance(bob, silverfish)) # true
print(isinstance(bob, bug)) # true
```

Note that the function `eat_food` is bound to the Unit, so it has access to the variable `food`. At the interpreter level, this binding creates a new binding scope (containing Unit properties) between the function scope and the function invocation scope. Only functions defined at Unit definition will be bound - functions added into the Unit later will have no binding.

Eventually, more Unit functionality will be added, like triggering effects when a Unit property changes.

# FROZEN EXPRESSIONS

`<>` can be written before an expression to Freeze it. A Frozen expression will not be evaluated until invoked using `()`. Frozen expressions can be freely assigned to other variables. Variable references will be set at frozen expression invocation, rather than at creation.

Every Expression can be frozen! This should (hopefully) allow for some creative program designs.

At the AST level, Freezing an expression means wrapping it in a Frozen node. When the Interpreter evaluates a Frozen expression, it will strip away the Frozen node and return the un-evaluated node inside.

Certain constructs that do not evaluate by default do not need to be explicitly frozen, such as Function Bodies.

```
-> a print(1)
-> b <>print(2)
-> c print(3)
b()
# prints 1, 3, 2
```

# BUILT-IN FUNCTIONS

Built-in functions are implemented as Python methods keyed to variables in the interpreter's global scope (environment). They may be invoked by simply invoking their identifier name, similar to a normal function invocation. Built-ins may be shadowed if the user assigns a different value to the built-in name, but then a warning will be printed to the console.

A list of all built-in functions:

```
# Generic built-ins:
print(expr) -> False                print to console
type(expr) -> string                get an expression's evaluated type
boolean(expr) -> boolean            convert to boolean
string(expr) -> string              convert to string
number(expr) -> number              convert to number
list(expr) -> list                  convert to list
size(expr) -> number                size of an item
isboolean(expr) -> boolean          check if is boolean
isstring(expr) -> boolean           check if is string
isnumber(expr) -> boolean           check if is number
islist(expr) -> boolean             check if is list

# List built-ins
getindexof(list, item) -> number    get item index from list by value
contains(list, item) -> boolean     whether item exists in list by value
slice(list, idx1, idx2) -> list     slice list by range [idx1, idx2)
replace(list, i1, i2) -> list       replace all occurrences of i1 with i2
lmap(list, function) -> list        list map
filter(list, function) -> list      list filter
insert(list, item, idx) -> item     inserts item into list at idx.
                                    inserts at end of list if
                                    idx not provided
pop(list, idx) -> item              removes and returns item at idx
                                    returns last item if idx not provided
find(list, fn) -> ite               get item from list by callback
findindexof(list, fn) -> number     get item index from list by callback
sum(list) -> value                  sum of all items in a list
difference(list) -> value           difference of all items in a list
product(list) -> value              product of all items in a list
quotient(list) -> value             quotient of all items in a list
remainder(list) -> value            remainder of all items in a list
lt(list) -> boolean                 < inequality chain
lte(list) -> boolean                <= inequality chain
gt(list) -> boolean                 > inequality chain
gte(list) -> boolean                >= inequality chain
equals(list) -> boolean             equality chain
all(list) -> boolean                whether all items in a list are truthy
some(list) -> boolean               whether at least one item in a list is truthy

# Map built-ins:
containskey(map, k) -> boolean      whether key exists in the map
containsvalue(map, v) -> boolean    whether value exists in the map
keys(map) -> list                   a list of all the keys
values(map) -> list                 a list of all the values
pairs(map) -> list[list]            a list of all key-value pairs [k, v]
delete(map, k) -> boolean           delete a key, returning whether a deletion occurred

# String built-ins:
getindexof(str, substr) -> number   starting index of substring match
contains(str, substr) -> boolean    whether substring exists in string
slice(str, idx1, idx2) -> str       slice string by range [idx1, idx2)
replace(str, i1, i2) -> str         replace all occurrences of i1 with i2
trim(str) -> str                    trim leading/trailing whitespace
trimleft(str) -> str                trim leading whitespace
trimright(str) -> str               trim trailing whitespace
uppercase(str) -> str               make every char uppercase
lowercase(str) -> str               make every char lowercase

# Number built-ins:
max(list) -> number                 maximum of a list of numbers
min(list) -> number                 minimum of a list of numbers
round(number, digits) -> number     round a number to digits decimals

# Unit built-ins:
blueprint(str, parent, map) -> b    create a new blueprint
isinstance(a, blueprint) -> bool    whether a is an instance of blueprint

# Error handling built-ins:
throw(str)                          throw an error
trycatch(expr1, expr2)              yields expr2 if expr1 throws
test(expr1, expr2, str) -> bool     test if expr1 = expr2
testthrows(expr1, str) -> bool      test if expr1 throws error

# HTTP built-ins
httpget(url, timeout) -> map        http get request
httppost(url, body, timeout) -> map http post request with map body
httpserver(port, gets, posts) -> v  creates and starts an http server responding with json.
                                    routes are maps of path:callback
```

# IMPORTS

Any top level variable in a .luna file can be imported by another .luna file using the syntax:

`from 'target_file' import target_variable`

`'target_file'` is a string describing the relative path of the imported file (relative to the file doing the importing). The import path may also be a Luna Standard Library name (see next section).

`target_variable` is an identifier describing the top level variable to be imported.

Importing variables will evaluate the imported file in a fresh import scope with nothing in it except builtins, find the variable to import, and set that variable in the current active scope of the runtime doing the importing.

Imported top-level scopes are cached based on the imported file's absolute path. Thus, multiple files importing the same variable all share the same imported variable by reference.

Imports are treated as AST nodes and are evaluated by the interpreter, and thus are allowed not just at the top of a file, but anywhere in a file!

Circular imports are determined using import paths rather than imported variables. They are not allowed, and will be detected before a file is run. If a circular import is found, it will be printed to the console, and luna code execution will not occur.

Importing a file without specifying any variables to import is allowed, and will simply run the file without actually importing anything:

`from 'target_file' import void`

# LUNA STANDARD LIBRARY

The Luna Standard Library refers to a collection of functions written in the Luna programming language itself. These functions can be imported using `from luna import fuction_name` (note that `luna` is an identifier name without quotes, rather than a string).

A list of all built-in functions:

```
freqmap(list) -> map                turn a list into a frequency map
```

# INTERPRETER

Luna's interpreter is a recursive tree-walking interpreter that evaluates expressions into runtime values.

Example of Python Interpreter code which produces and executes a recursive Factorial function with `n=4` to yield `24`:

```
fact = Function(
  ["n"],
  Program([
    IfThenElse(
      Lte([AccessorGet("n"), 2]),
      AccessorGet("n"),
      Product([
        AccessorGet("n"),
        Invoke(AccessorGet("fact"), [Difference([AccessorGet("n"), 1])])
      ])
    )
  ])
)
p = Program([
  AccessorSet("fact", fact),
  Invoke(AccessorGet("fact"), [4])
])
luna_eval(p) == 24 # True
```

The actual Luna code to generate this interpreter code could be:

```
-> fact f(n){
  n <= 2 >>
  n !>
  n * fact(n - 1)
}
fact(4)
```

# PARSER

Luna's Parser is a recursive descent parser that takes a list of tokens and converts it into an AST of Expression nodes. The operator precedence section earlier is fully implemented here.

# TOKENIZER, LEXER

Luna's Tokenizer is implemented as a finite state machine. It iterates through all charaters in a `.luna` file and breaks them down into a 1D array of tokens. A second lexing pass is then done to combine multi-character tokens into singular tokens, and then the result is sent to the parser.

Examples of Tokens include:

- `String`, `Number`, `True`, `False`, `Name`, `Equals`, `Minus`

# BOOTSTRAPPING

This project requires Python 3.13.

Note: the language is still in development and many key features are missing, so I wouldn't recommend using it seriously for now. However, it will work if you wish to install it, and you will be able to write some basic `.luna` files!

All bootstrapping commands below should be run from the root directory.

To install dependencies:

`python -m pip install -e .`

To install all dependencies including dev dependencies like pytest:

`python -m pip install -e ".[test]"`

Optionally, install the Luna programming language from GitHub:

`python -m pip install git+https://github.com/smokie777/luna-programming-language.git`

Run your first .luna file!

`luna helloworld.luna`

To install the Luna VSCode Extension and get syntax highlighting:

1. Copy the `local.luna-language-0.0.1` folder to `.vscode\extensions` (wherever you have VSCode installed)
2. Find the extension in VSCode and install it, then reload the window.

To install the Luna file icon, follow the instructions in `installer/installer.txt`

# TESTING

All testing commands should be run from the root directory:

`python -m pytest` to run all test files and methods starting with `test_`

`python -m pytest -s` to run all tests, and also see print() statements

`python -m pytest parser/tests/test_parse.py` to run one specific test file

`python -m pytest parser/tests/test_parse.py::test_parse_or` to run one specific test method

`python -m mypy --explicit-package-bases --follow-imports=silent --exclude '(^|/)tests/' main.py tokenizer parser interpreter common` to run type checking

`luna integration_tests/run_integration_tests.luna` to run the integration test suite, written in Luna itself!
