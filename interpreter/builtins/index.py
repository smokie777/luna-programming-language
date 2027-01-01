# index.py

from .builtins_generic import builtins_generic
from .builtins_list import builtins_list
from .builtins_map import builtins_map
from .builtins_string import builtins_string
from .builtins_number import builtins_number
from .builtins_unit import builtins_unit
from .builtins_http import builtins_http
from .builtins_error_handling import builtins_error_handling
from .bulitins_filesystem import builtins_filesystem

builtins = (
  builtins_generic
  + builtins_list
  + builtins_string
  + builtins_map
  + builtins_number
  + builtins_unit
  + builtins_http
  + builtins_error_handling
  + builtins_filesystem
)
