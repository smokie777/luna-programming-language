# error_handling.py

from .Trace import Trace

# this file contains all errors that can be thrown during luna code execution.
# error objects are currently not exposed to the user,
# but the type of error will be printed, should an error arise.

# root errors

# root luna error class
class LunaError(Exception):
  def __init__(self, *args):
    super().__init__(*args)
    self.stacktrace: list[Trace] = []
# root error thrown during runtime (code interpretation)
class LunaRuntimeError(LunaError):
  pass
# root error thrown during compilation (tokenizing, parsing)
class LunaCompilerError(LunaError):
  pass

# leaf errors

# thrown during interpretation
class LunaInterpreterError(LunaRuntimeError):
  pass
# thrown by the builtin function "test"
class LunaTestError(LunaRuntimeError):
  pass
# thrown by the builtin function "throw"
class LunaCustomError(LunaRuntimeError):
  pass
# thrown if filesystem access caused an error
class LunaFilesystemError(LunaRuntimeError):
  pass
# thrown during parsing
class LunaParserError(LunaCompilerError):
  pass
# thrown during tokenizing
class LunaTokenizerError(LunaCompilerError):
  pass
