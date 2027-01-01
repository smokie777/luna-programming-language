# bulitins_http.py

from http.server import BaseHTTPRequestHandler, HTTPServer
from ..utils import mutate_exact_num_args
from common.error_handling import LunaInterpreterError
from ..eval_helpers import eval_to_int_or_throw, eval_to_map_or_throw, eval_to_string_or_throw, eval_invoke_function
from ..adapters import python_to_luna_value, luna_to_json_value
from ..expressions import Function, BuiltinFunction
from ..LunaVoid import luna_void
from ..interpreter_types import LunaMap
from ..adapters import python_to_luna_value, luna_to_json_value
import json
import requests

def builtin_httpget(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "httpget")
  url = eval_to_string_or_throw(args[0], eval_fn, env, "httpget arg 1 (url)")
  timeout = 7 if args[1] is None else eval_to_int_or_throw(args[1], eval_fn, env, "httpget arg 2 (timeout seconds)")
  if timeout <= 0:
    raise LunaInterpreterError(f'httpget timeout seconds must be > 0, if provided. Got: {timeout}')
  try:
    response = requests.get(url, timeout=timeout)
  except requests.exceptions.RequestException:
    raise LunaInterpreterError(f'An unknown error occurred during GET request to {url}')
  ret = LunaMap()
  ret.set('status_code', python_to_luna_value(response.status_code))
  ret.set('headers', python_to_luna_value(response.headers))
  ret.set('payload', python_to_luna_value(response.json()))
  return ret

def builtin_httppost(eval_fn, env, args):
  mutate_exact_num_args(args, 3, "httppost")
  url = eval_to_string_or_throw(args[0], eval_fn, env, "httppost arg 1 (url)")
  body = LunaMap() if args[1] is None else eval_to_map_or_throw(
    args[1], eval_fn, env, "httppost arg 2 (body)"
  )
  body = luna_to_json_value(body)
  timeout = 7
  if args[2] is not None:
    timeout = eval_to_int_or_throw(args[2], eval_fn, env, "httpget arg 2 (timeout seconds)")
  if timeout <= 0:
    raise LunaInterpreterError(f'httppost timeout seconds must be > 0, if provided. Got: {timeout}')
  try:
    response = requests.post(
      url,
      json=body, # the python dict is automatically serialized and encoded by requests
      timeout=timeout,
    )
  except requests.exceptions.RequestException:
    raise LunaInterpreterError(f'An unknown error occurred during POST request to {url}')
  ret = LunaMap()
  ret.set('status_code', python_to_luna_value(response.status_code))
  ret.set('headers', python_to_luna_value(response.headers))
  ret.set('payload', python_to_luna_value(response.json()))
  return ret

def _validate_httpserver_routes(routes: LunaMap):
  for k, v in routes.items():
    if not isinstance(k, str):
      raise LunaInterpreterError(f'httpserver route paths must be strings. Got: {k}')
    if not isinstance(v, Function):
      raise LunaInterpreterError(f'httpserver route callbacks must be functions. Got: {v}')

# creates and starts an http server built using python's http.server.
# the server:
#   - reads and responds with json only
#   - is single-threaded
#   - supports GET and POST requests
#   - query params are not yet supported.
def builtin_httpserver(eval_fn, env, args):
  mutate_exact_num_args(args, 3, "httpserver")
  port = eval_to_int_or_throw(args[0], eval_fn, env, "httpserver arg 1 (port)")
  get_routes = eval_to_map_or_throw(args[1], eval_fn, env, "httpserver arg 2 (GET routes)")
  post_routes = eval_to_map_or_throw(args[2], eval_fn, env, "httpserver arg 3 (POST routes)")
  if not 1 <= port <= 65535:
    raise LunaInterpreterError(f'httpserver port must be between 1 and 65535. Got: {port}')
  _validate_httpserver_routes(get_routes)
  _validate_httpserver_routes(post_routes)

  class LunaHTTPServerRoutes(BaseHTTPRequestHandler):
    def respond(self, data, status=200):
      body = json.dumps(data).encode("utf-8")
      self.send_response(status)
      self.send_header("Content-Type", "application/json")
      self.send_header("Content-Length", str(len(body)))
      self.end_headers()
      self.wfile.write(body)

    def do_GET(self):
      payload = None
      status_code = 200
      if get_routes.containskey(self.path):
        cb = get_routes.get(self.path)
        try:
          payload = luna_to_json_value(eval_invoke_function(cb, [], eval_fn, env))
        except Exception:
          payload = { "error": f'GET route {self.path} threw an exception while executing the route callback.' }
          status_code = 500
      else:
        payload = { "error": f'GET route {self.path} not found' }
        status_code = 404
      self.respond(payload, status_code)

    def do_POST(self):
      payload = None
      status_code = 200
      if post_routes.containskey(self.path):
        try:
          length = int(self.headers["Content-Length"])
          data = python_to_luna_value(json.loads(self.rfile.read(length)))
        except Exception:
          payload = { "error": f'POST route {self.path} could not parse the request body. The body should be valid JSON.' }
          status_code = 400
        cb = post_routes.get(self.path)
        try:
          payload = luna_to_json_value(eval_invoke_function(cb, [data], eval_fn, env))
        except Exception:
          payload = { "error": f'POST route {self.path} threw an exception while executing the route callback.' }
          status_code = 500
      else:
        payload = { "error": f'POST route {self.path} not found' }
        status_code = 404
      self.respond(payload, status_code)

  try:
    # use 127.0.0.1 instead of localhost for both server and requests.
    # windows will resolve ::1 before 127.0.0.1, resulting in seconds of delay
    server = HTTPServer(("127.0.0.1", port), LunaHTTPServerRoutes)
  except OSError:
    raise LunaInterpreterError(f'httpserver could not start on port: {port}')
  with server:
    print(f'Luna httpserver running on: http://127.0.0.1:{port}')
    try:
      server.serve_forever()
    except KeyboardInterrupt:
      print('Luna httpserver stopped.')

  return luna_void

builtins_http = (
  ("httpget", BuiltinFunction(builtin_httpget)),
  ("httppost", BuiltinFunction(builtin_httppost)),
  ("httpserver", BuiltinFunction(builtin_httpserver)),
)
