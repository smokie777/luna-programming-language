# mappings.py

from tokenizer.Token import TokenDivide, TokenEquals, TokenGt, TokenGte, TokenLt, TokenLte, TokenMinus, TokenNotEquals, TokenPercent, TokenPlus, TokenTimes, TokenCaret
from interpreter.operators import EqualityOp, AdditionOp, MultiplicationOp
from interpreter.equals import luna_equals, luna_notequals
from interpreter.inequality import luna_lt, luna_gt, luna_lte, luna_gte
from interpreter.arithmetic import luna_plus, luna_minus, luna_divide, luna_times, luna_remainder
from interpreter.expressions import Sum, Difference, Product, Quotient, RemainderAll, Exponent

TOKEN_TO_EQUALITY_OP = {
  TokenEquals: EqualityOp.EQUALS,
  TokenLt: EqualityOp.LT,
  TokenLte: EqualityOp.LTE,
  TokenGt: EqualityOp.GT,
  TokenGte: EqualityOp.GTE,
  TokenNotEquals: EqualityOp.NOTEQUALS,
}

TOKEN_TO_ADDITION_OP = {
  TokenPlus: AdditionOp.PLUS,
  TokenMinus: AdditionOp.MINUS
}

TOKEN_TO_MULTIPLICATION_OP = {
  TokenTimes: MultiplicationOp.TIMES,
  TokenDivide: MultiplicationOp.DIVIDE,
  TokenPercent: MultiplicationOp.PERCENT
}

TOKEN_TO_ARITHMETIC_EXPR = {
  TokenPlus: Sum,
  TokenMinus: Difference,
  TokenTimes: Product,
  TokenDivide: Quotient,
  TokenPercent: RemainderAll,
  TokenCaret: Exponent,
}

EQUALITY_OP_TO_EVAL_FN = {
  EqualityOp.EQUALS: luna_equals,
  EqualityOp.LT: luna_lt,
  EqualityOp.GT: luna_gt,
  EqualityOp.LTE: luna_lte,
  EqualityOp.GTE: luna_gte,
  EqualityOp.NOTEQUALS: luna_notequals,
}

ADDITION_OP_TO_EVAL_FN = {
  AdditionOp.PLUS: luna_plus,
  AdditionOp.MINUS: luna_minus,
}

MULTIPLICATION_OP_TO_EVAL_FN = {
  MultiplicationOp.TIMES: luna_times,
  MultiplicationOp.DIVIDE: luna_divide,
  MultiplicationOp.PERCENT: luna_remainder
}
