# test_adapters.py

import pytest
from ..LunaMap import LunaMap
from ..luna_void import luna_void
from ..equals import luna_equals
from ..adapters import python_to_luna_value, luna_to_json_value

def test_json_python_to_luna_value():
  json = {
    'num': 1,
    'str': 'str',
    'none': None,
    'true': True,
    'false': False,
    'list': [1,2,3],
    'nested_list': [1,2,[3,4,5]],
    'dict': {'num': 1},
    'nested_dict': {'nested':{'num': 2}}
  }
  expected_aa = [
    ['num', 1],
    ['str', 'str'],
    ['none', luna_void],
    ['true', True],
    ['false', False],
    ['list', [1,2,3]],
    ['nested_list', [1,2,[3,4,5]]],
    ['dict', LunaMap([['num', 1]])],
    ['nested_dict', LunaMap([['nested', LunaMap([['num', 2]])]])],
  ]
  for idx, v in enumerate(json.values()):
    assert luna_equals(python_to_luna_value(v), expected_aa[idx][1])
  assert luna_equals(python_to_luna_value(json), LunaMap(expected_aa))

def test_json_luna_value_to_python():
  expected_json = {
    'num': 1,
    'str': 'str',
    'none': None,
    'true': True,
    'false': False,
    'list': [1,2,3],
    'nested_list': [1,2,[3,4,5]],
    'dict': {'num': 1},
    'nested_dict': {'nested':{'num': 2}}
  }
  aa = [
    ['num', 1],
    ['str', 'str'],
    ['none', luna_void],
    ['true', True],
    ['false', False],
    ['list', [1,2,3]],
    ['nested_list', [1,2,[3,4,5]]],
    ['dict', LunaMap([['num', 1]])],
    ['nested_dict', LunaMap([['nested', LunaMap([['num', 2]])]])],
  ]
  expected_json_values = list(expected_json.values())
  for idx, item in enumerate(aa):
    assert luna_to_json_value(item[1]) == expected_json_values[idx]
  assert luna_to_json_value(LunaMap(aa)) == expected_json
