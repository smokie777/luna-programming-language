# test_parse.py

import pytest
from ..luna_parse import luna_parse
from interpreter.expressions import *
from interpreter.operators import EqualityOp
from interpreter.LunaVoid import luna_void
from tokenizer.luna_tokenize import luna_tokenize

def assert_parse_expr_tokens(source, expected):
  assert luna_parse(luna_tokenize(source)) == Program([expected])

def test_parse_empty_file():
  assert luna_parse(luna_tokenize("")) == Program([])

def test_parse_ternary():
  assert_parse_expr_tokens("3 >> 'three' !> 'not three'", IfThenElse( 
    3, "three", "not three"
  ))
  assert_parse_expr_tokens("true >> (true >> 'yay' !> 'nay') !> 'nay 2'", IfThenElse(
    True, IfThenElse(True, 'yay', 'nay'), 'nay 2'
  ))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("3 >> 'three'"))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("true >> true >> 'yay' !> 'nay' !> 'nay 2'"))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("3 !> 'three'"))

def test_parse_ifthenelse():
  assert_parse_expr_tokens("if(3){'three'}", IfThenElse(
    3, Program(["three"]), None
  ))
  assert_parse_expr_tokens("if(3){'three'}else{'notthree'}", IfThenElse(
    3, Program(["three"]), Program(["notthree"])
  ))

def test_parse_or():
  assert_parse_expr_tokens("3 | 4", Some([3,4])) 
  assert_parse_expr_tokens("3 | 4 | 5", Some([3,4,5])) 

def test_parse_and():
  assert_parse_expr_tokens("3 & 4", All([3,4])) 
  assert_parse_expr_tokens("3 & 4 & 5", All([3,4,5])) 

def test_parse_equality():
  assert_parse_expr_tokens("3 < 4", Lt([3, 4]))
  assert_parse_expr_tokens("3 < 4 < 5", Lt([3, 4, 5]))
  assert_parse_expr_tokens("3 <= 4", Lte([3, 4]))
  assert_parse_expr_tokens("3 <= 4 <= 5", Lte([3, 4, 5]))
  assert_parse_expr_tokens("3 > 4", Gt([3, 4]))
  assert_parse_expr_tokens("3 > 4 > 5", Gt([3, 4, 5]))
  assert_parse_expr_tokens("3 >= 4", Gte([3, 4]))
  assert_parse_expr_tokens("3 >= 4 >= 5", Gte([3, 4, 5]))
  assert_parse_expr_tokens("3 = 4", Equals([3, 4]))
  assert_parse_expr_tokens("3 = 4 = 5", Equals([3, 4, 5]))
  assert_parse_expr_tokens("3 != 4 != 5", NotEquals([3, 4, 5]))

def test_parse_addition():
  assert_parse_expr_tokens("3 + 4", Sum([3,4])) 
  assert_parse_expr_tokens("3 + 4 + 5", Sum([3,4,5])) 
  assert_parse_expr_tokens("3 - 4", Difference([3,4])) 
  assert_parse_expr_tokens("3 - 4 - 5", Difference([3,4,5])) 

def test_parse_multiplication():
  assert_parse_expr_tokens("3 * 4", Product([3,4])) 
  assert_parse_expr_tokens("3 * 4 * 5", Product([3,4,5])) 
  assert_parse_expr_tokens("3 / 4", Quotient([3,4])) 
  assert_parse_expr_tokens("3 / 4 / 5", Quotient([3,4,5])) 
  assert_parse_expr_tokens("3 % 4", RemainderAll([3,4])) 
  assert_parse_expr_tokens("3 % 4 % 5", RemainderAll([3,4,5])) 

def test_parse_exponent():
  assert_parse_expr_tokens("3 ^ 4", Exponent([3,4])) 
  assert_parse_expr_tokens("3 ^ 4 ^ 5", Exponent([3,4,5])) 

def test_parse_inverse():
  assert_parse_expr_tokens("-3", Inverse(3))
  assert_parse_expr_tokens("---3", Inverse(Inverse(Inverse(3))))
  assert_parse_expr_tokens("3- -3", Difference([3, Inverse(3)]))

def test_parse_newlines():
  assert_parse_expr_tokens("3+\n(\n4+5\n)", Sum([3, Sum([4,5])])) 

def test_parse_operator_chain():
  assert_parse_expr_tokens(
    "3 >> 3 | 4 & 5 <= 6 + 7 * 8 ^ -9(10) !> 'not three'",
    IfThenElse(
      3,
      Some([
        3,
        All([
          4,
          EqualityChain([
            5,
            Sum([
              6,
              Product([
                7,
                Exponent([
                  8,
                  Inverse(
                    Invoke(9, [10])
                  )
                ])
              ])
            ])
          ], [EqualityOp.LTE])
        ])
      ]),
      "not three"
    )
  )

def test_parse_keyword_no_args():
  assert_parse_expr_tokens("true", True)
  assert_parse_expr_tokens("false", False)
  assert_parse_expr_tokens("continue", Continue())
  assert_parse_expr_tokens("break", Break())

def test_parse_keyword_with_args():
  assert_parse_expr_tokens("return", Return(False))
  assert_parse_expr_tokens("return(3)", Return(3))
  assert_parse_expr_tokens("return(3+4)", Return(Sum([3, 4])))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("return(1, 2)"))

def test_parse_args():
  # enable once we can make fn with no args
  # assert_parse_expr_tokens("print(\n\n\n)", Print(Sum([3, 4])))
  result = Invoke(AccessorGet('print'), [3, 4])
  assert_parse_expr_tokens("print(3, 4)", result)
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("print(3 4)"))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("print(3+4"))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("print3+4)"))

def test_parse_AccessorSet():
  assert_parse_expr_tokens("-> x 4", AccessorSet("x", 4))
  assert_parse_expr_tokens("-> x 3 + 4", AccessorSet("x", Sum([3, 4])))
  assert_parse_expr_tokens("=> x 4", AccessorSet("x", 4, True))

def test_parse_freeze():
  assert_parse_expr_tokens("<>loop(3){4}", Frozen(Loop(3, None, None, Program([4]))))

def test_parse_program():
  assert_parse_expr_tokens("{3}", Program([3]))
  assert_parse_expr_tokens("{3+4}", Program([Sum([3,4])]))
  assert_parse_expr_tokens("{3\n4}", Program([3, 4]))
  assert_parse_expr_tokens("{\n\n1\n\n2\n\n}", Program([1, 2]))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("{3 3}"))

def test_parse_function():
  assert_parse_expr_tokens("function(){}", Function([], Program([])))
  assert_parse_expr_tokens("f(){}", Function([], Program([])))
  assert_parse_expr_tokens("function(arg){4}", Function(["arg"], Program([4])))

def test_parse_loop():
  assert_parse_expr_tokens("loop(3){4}", Loop(3, None, None, Program([4])))
  assert_parse_expr_tokens("loop(3, item){4}", Loop(3, "item", None, Program([4])))
  assert_parse_expr_tokens("loop(3, item, idx){4}", Loop(3, "item", "idx", Program([4])))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("loop(){4}"))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("loop(3, a, b, c){4}"))

def test_parse_invalid_chars_after_expr():
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("3 3"))

def test_parse_comma_separated_seq():
  result = Invoke(AccessorGet('print'), [3, 4])
  assert_parse_expr_tokens("print(3, 4)", result)
  assert_parse_expr_tokens("print(3, 4,)", result)
  assert_parse_expr_tokens("print(3,\n4)", result)
  assert_parse_expr_tokens("print(\n3,\n4\n)", result)
  assert_parse_expr_tokens("print(\n\n3,\n\n4\n\n)", result)
  assert_parse_expr_tokens("print(\n3,\n4,\n)", result)
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("[,]"))
  assert_parse_expr_tokens("[ \n ]", ListExpr([]))
  assert_parse_expr_tokens("[1,2,3,]", ListExpr([1,2,3]))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("[1,2,3,,]"))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("[,1,2,3,]"))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("[1,2,,3,]"))
  assert_parse_expr_tokens("[1,2,3+4]", ListExpr([1,2,Sum([3,4])]))
  assert_parse_expr_tokens("[\n1,\n2,\n3,\n]", ListExpr([1,2,3]))
  assert_parse_expr_tokens("[\n1,\n2,\n3\n]", ListExpr([1,2,3]))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("[1,2\n,3,]"))

def test_parse_list_and_parse_comma_separated_seq():
  assert_parse_expr_tokens("[]", ListExpr([]))
  assert_parse_expr_tokens("[1,2,3]", ListExpr([1,2,3]))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("[1 2]"))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("[1,2"))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("1,2]"))

def test_parse_switch():
  assert_parse_expr_tokens(
    "switch(3+4)`6:'six',7:'seven'`",
    Switch(Sum([3, 4]), [(6, "six"), (7, "seven")])
  )
  assert_parse_expr_tokens(
    "switch(3+4)`6:'six',7:'seven',_:'default_branch'`",
    Switch(Sum([3, 4]), [
      (6, "six"),
      (7, "seven"),
      (SwitchCatchAllCase(), "default_branch")
    ])
  )
  assert_parse_expr_tokens(
    """
    switch(3+4)`
      6: 'six',
      7:'seven',
      _:'default_branch'
    `
    """,
    Switch(Sum([3, 4]), [
      (6, "six"),
      (7, "seven"),
      (SwitchCatchAllCase(), "default_branch")
    ])
  )
  
def test_parse_map():
  assert_parse_expr_tokens(
    "map`6:'six',7:'seven'`",
    MapExpr([[6, "six"], [7, "seven"]])
  )
  assert_parse_expr_tokens(
    "map``",
    MapExpr([])
  )

def test_parse_invocation():
  assert_parse_expr_tokens("x()", Invoke(AccessorGet("x"), []))
  assert_parse_expr_tokens("x(1, 2, 3)", Invoke(AccessorGet("x"), [1, 2, 3]))
  assert_parse_expr_tokens("x(\n1,\n2,\n3)", Invoke(AccessorGet("x"), [1, 2, 3]))
  assert_parse_expr_tokens("function(arg){4}()", Invoke(Function(["arg"], Program([4]))))
  assert_parse_expr_tokens("x()()()", Invoke(Invoke(Invoke(AccessorGet("x"), []), []), []))

def test_parse_accessor_get():
  assert_parse_expr_tokens("a", AccessorGet("a"))
  assert_parse_expr_tokens("a\\('b')", AccessorGet(["a", "b"]))
  assert_parse_expr_tokens("a\\b", AccessorGet(["a", "b"]))
  assert_parse_expr_tokens("a\\b\\c", AccessorGet(["a", "b", "c"]))
  assert_parse_expr_tokens("a\\(3)", AccessorGet(["a", 3]))
  assert_parse_expr_tokens("a\\(3)\\c", AccessorGet(["a", 3, "c"]))
  assert_parse_expr_tokens("a\\(3+4)\\c", AccessorGet(["a", Sum([3, 4]), "c"]))

def test_parse_accessor_set():
  assert_parse_expr_tokens("-> a 3", AccessorSet("a", 3))
  assert_parse_expr_tokens("-> a\\('b') 3", AccessorSet(["a", "b"], 3))
  assert_parse_expr_tokens("-> a\\b 3", AccessorSet(["a", "b"], 3))
  assert_parse_expr_tokens("-> a\\b\\c 3", AccessorSet(["a", "b", "c"], 3))
  assert_parse_expr_tokens("-> a\\(3) 3", AccessorSet(["a", 3], 3))
  assert_parse_expr_tokens("-> a\\(3)\\c 3", AccessorSet(["a", 3, "c"], 3))
  assert_parse_expr_tokens("-> a\\(3+4)\\c 3", AccessorSet(["a", Sum([3, 4]), "c"], 3))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("-> loop 3"))
  with pytest.raises(Exception):
    luna_parse(luna_tokenize("-> 'loop' 3"))
  assert_parse_expr_tokens("-> a\\loop 3", AccessorSet(["a", 'loop'], 3))
  assert_parse_expr_tokens("-> a\\('loop') 3", AccessorSet(["a", 'loop'], 3))

def test_parse_compound_assignment():
  assert_parse_expr_tokens("->+ a 3", AccessorSet("a", Sum(
    [AccessorGet("a"), 3]
  )))
  assert_parse_expr_tokens("->- a 3", AccessorSet("a", Difference(
    [AccessorGet("a"), 3]
  )))
  assert_parse_expr_tokens("->* a 3", AccessorSet("a", Product(
    [AccessorGet("a"), 3]
  )))
  assert_parse_expr_tokens("->/ a 3", AccessorSet("a", Quotient(
    [AccessorGet("a"), 3]
  )))
  assert_parse_expr_tokens("->% a 3", AccessorSet("a", RemainderAll(
    [AccessorGet("a"), 3]
  )))
  assert_parse_expr_tokens("->^ a 3", AccessorSet("a", Exponent(
    [AccessorGet("a"), 3]
  )))
  assert_parse_expr_tokens("=>+ a 3", AccessorSet("a", Sum(
    [AccessorGet("a"), 3]
  ), True))

def test_parse_import():
  assert_parse_expr_tokens(
    "from 'filename' import a",
    Import("filename", ["a"])
  )
  assert_parse_expr_tokens(
    "from \"filename\" import a",
    Import("filename", ["a"])
  )
  assert_parse_expr_tokens(
    "from 'filename' import a, b",
    Import("filename", ["a", "b"])
  )
  assert_parse_expr_tokens(
    "from 'a/b/filename' import a, b",
    Import("a/b/filename", ["a", "b"])
  )
  assert_parse_expr_tokens(
    "from 'a/b/filename' import a, b",
    Import("a/b/filename", ["a", "b"])
  )
  assert_parse_expr_tokens(
    "from 'a/b/file.name_123' import a, b",
    Import("a/b/file.name_123", ["a", "b"])
  )
  assert_parse_expr_tokens(
    "# from 'filename' import a\n3",
    3
  )
  assert_parse_expr_tokens(
    "\"from 'filename' import a\"",
    "from 'filename' import a"
  )
  assert_parse_expr_tokens(
    "fromvarname",
    AccessorGet("fromvarname")
  )

def test_parse_comma_sep_seq_newline_termination():
  assert_parse_expr_tokens(
    "from 'filename' import a,",
    Import("filename", ["a"])
  )
  luna_parse(luna_tokenize("from 'filename' import a,\nb")) == Program([
    Import("filename", ["a"]),
    AccessorGet(["b"])
  ])

def test_parse_error_coalescing():
  assert_parse_expr_tokens(
    "1 / 0 !? 0",
    ErrorCoalescing(Quotient([1, 0]), 0)
  )

def test_parse_void_coalescing():
  assert_parse_expr_tokens(
    "void ?? 0",
    VoidCoalescing(luna_void, 0)
  )
