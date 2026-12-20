# error_handling.py

# thrown by the builtin function "error"
class LunaRuntimeError(Exception):
  pass

# thrown by the builtin function "test"
class LunaTestError(Exception):
  pass

class LunaInterpreterError(Exception):
  pass

class LunaParserError(Exception):
  pass

class LunaTokenizerError(Exception):
  pass

class LunaFilesystemError(Exception):
  pass
