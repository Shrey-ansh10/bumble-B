# Bumble-B

> A lightweight, WSGI-compliant Python web framework built from scratch to understand how modern backend frameworks work under the hood.

![Python](https://img.shields.io/badge/Python-3.13+-3776AB?logo=python&logoColor=white)
![WSGI](https://img.shields.io/badge/Standard-WSGI%20(PEP%203333)-2EA44F)
![Gunicorn](https://img.shields.io/badge/Server-Gunicorn-499848)
![uv](https://img.shields.io/badge/Package%20Manager-uv-DE5FE9)

**Bumble-B** implements the Python **WSGI** specification directly on top of standard-library primitives (plus `parse` for dynamic URL matching and `gunicorn` as the WSGI server). It demonstrates the core building blocks of frameworks like Flask and Django—routing, middleware, request/response abstractions, class-based views, and HTML templating—in a compact, readable codebase.

> Want the theory behind how WSGI works? Read the companion notes in [framework.md](framework.md) and run the minimal raw-WSGI demo in [01_wsgi_basics.py](01_wsgi_basics.py).

---

## Features

- **WSGI Compliant Core:** `Bumbel` implements `__call__(environ, start_response)`, making it compatible with any WSGI server (Gunicorn, Waitress, `wsgiref`, etc.).
- **Decorator-Based Routing:** Register endpoints with `@bumble.get()` and `@bumble.post()` backed by a single DRY `router()` helper.
- **Dynamic Path Parameters:** Match URL patterns like `/user/{id}` using `parse` and pass extracted parameters straight into handler arguments (`**path_params`). Static routes are checked first ($O(1)$) to prevent dynamic patterns from shadowing exact paths.
- **Class-Based Routing:** Group HTTP method handlers (`get`, `post`, `put`, `delete`, `patch`) inside a class decorated with `@bumble.route()`.
- **Middleware Support:** Run callable middleware functions both **globally** (on every request via `Bumbel(middlewares=[...])`) and **per route** (via `middlewares=[...]` on route decorators).
- **Request Abstraction:** Converts the raw WSGI `environ` dictionary into attribute access on a `Request` object and parses query strings into `request.queries`.
- **Response Abstraction & Templating:**
  - `res.send(status, content)` for consistent JSON responses with automatic `Content-Type: application/json`.
  - `res.render(template_name, context)` for a minimal regex-based HTML template engine supporting `{{ variable }}` placeholders.
- **Automatic HTTP Error Handling:** Returns `404 Not Found` for unknown routes and `405 Method Not Allowed` when a path exists without the requested HTTP method.

---

## Architecture & Request Lifecycle

Every incoming HTTP request flows through a clean separation of layers: **WSGI Server → Bumble-B Core → Middleware → Route Handler → Response Serialization**.

```mermaid
flowchart TD
    Client["Client (Browser / curl)"] -->|"HTTP Request"| Server["WSGI Server (Gunicorn / wsgiref)"]
    Server -->|"calls bumble(environ, start_response)"| Core["Bumbel.__call__"]

    Core --> Req["Wrap environ in Request object<br/>(attributes + parsed query params)"]
    Req --> GlobalMW["Run Global Middlewares"]
    GlobalMW --> Router{"Route Lookup"}

    Router -->|"1. Exact match in self.routes"| Found["Matched Route"]
    Router -->|"2. Fallback: parse(pattern, path)"| Found
    Router -->|"No match"| Err404["404 NOT FOUND"]

    Found --> MethodCheck{"HTTP Method Exists?"}
    MethodCheck -->|"No"| Err405["405 METHOD NOT ALLOWED"]
    MethodCheck -->|"Yes"| RouteMW["Run Route-Specific Middlewares"]

    RouteMW --> Handler["Call handler(request, response, **path_params)"]
    Handler -->|"res.send() -> JSON<br/>res.render() -> HTML"| Resp["Response Object<br/>(status, headers, body)"]

    Err404 --> Resp
    Err405 --> Resp

    Resp --> StartResp["start_response(status, headers)"]
    StartResp --> Encode["Encode Body to bytes<br/>(bytes / UTF-8 HTML / JSON)"]
    Encode -->|"return [response_body]"| Server
    Server -->|"HTTP Response"| Client
```

---

## Project Structure

```text
bumble-B/
├── bumble.py           # Core framework: Bumbel WSGI callable, routing, middleware & class-based views
├── request.py          # Request abstraction: maps WSGI environ keys to attributes & parses query strings
├── response.py         # Response abstraction: JSON send() helper & regex-based HTML render() engine
├── app.py              # Demo application showcasing static, dynamic, middleware & class-based routes
├── index.html          # Sample HTML template with {{ name }} and {{ message }} placeholders
├── 01_wsgi_basics.py   # Standalone raw-WSGI demo using Python's built-in wsgiref server
├── framework.md        # Deep-dive notes: Web Servers, WSGI (PEP 3333), ASGI & framework design
├── images/             # Diagrams referenced by framework.md
│   ├── image.png       #   - WSGI request–response flow
│   └── image-1.png     #   - Framework lifecycle inside a WSGI callable
├── main.py             # Minimal entry script printing a project greeting
├── pyproject.toml      # Project metadata & dependencies (Python >= 3.13)
└── uv.lock             # Locked dependency versions for reproducible installs
```

### Module Overview

| File | Responsibility |
| :--- | :--- |
| [bumble.py](bumble.py) | Defines `Bumbel`, `SUPPORTED_REQ_METHODS` (`GET`, `POST`, `PUT`, `DELETE`, `PATCH`), route registration (`router`, `get`, `post`, `route`), middleware execution, and WSGI entry point (`__call__`). |
| [request.py](request.py) | Defines `Request`, converting `environ` keys (e.g., `REQUEST_METHOD`, `PATH_INFO`, `QUERY_STRING`) into lowercase underscore attributes and populating `self.queries`. |
| [response.py](response.py) | Defines `Response` with safe defaults (`404 NOT FOUND`), `send()` for JSON payloads, and `render()` for substituting `{{ key }}` placeholders in `.html` templates. |
| [app.py](app.py) | Example backend built with Bumble-B demonstrating global/local middleware, static & dynamic routes, and class-based routing (`User`). |
| [index.html](index.html) | Demo HTML template rendered by `GET /users` via `res.render("index", {...})`. |
| [01_wsgi_basics.py](01_wsgi_basics.py) | Early learning sandbox showing the raw `app(environ, start_response)` contract with both a mocked server and `wsgiref.simple_server`. |
| [framework.md](framework.md) | Written guide explaining web servers, WSGI vs. ASGI, and why frameworks exist. |

---

## Quick Start

### Prerequisites
- Python **3.13+**
- [`uv`](https://docs.astral.sh/uv/) (recommended) or `pip`

### Installation

```bash
git clone https://github.com/Shrey-ansh10/bumble-B.git
cd bumble-B
uv sync
```

*(Alternatively, activate a virtual environment and install `gunicorn>=27.0.1` and `parse>=1.22.4`.)*

### Run the Demo App

Start the example application using Gunicorn:

```bash
uv run gunicorn app:bumble --bind 127.0.0.1:8000 --reload
```

Or using Python's built-in `wsgiref` server for a quick check without Gunicorn:

```bash
uv run python -c "from wsgiref.simple_server import make_server; from app import bumble; print('Serving on http://127.0.0.1:8000'); make_server('127.0.0.1', 8000, bumble).serve_forever()"
```

### Try the Endpoints

| Request | Description | Expected Status |
| :--- | :--- | :--- |
| `GET /` | Static route returning JSON | `200 OK` |
| `GET /user/42` | Dynamic route with `id` param + route-specific middleware | `200 OK` |
| `POST /user/42` | Dynamic `POST` route with route-specific middleware | `200 OK` |
| `GET /users` | Class-based route rendering [index.html](index.html) | `200 OK` |
| `POST /users` | Class-based `POST` route returning JSON | `200 OK` |
| `DELETE /users` | Registered path, unsupported method | `405 METHOD NOT ALLOWED` |
| `GET /unknown` | Unregistered path | `404 NOT FOUND` |

```bash
curl -i http://127.0.0.1:8000/
curl -i http://127.0.0.1:8000/user/42
curl -i -X POST http://127.0.0.1:8000/user/42
curl -i http://127.0.0.1:8000/users
curl -i -X POST http://127.0.0.1:8000/users
curl -i -X DELETE http://127.0.0.1:8000/users
curl -i http://127.0.0.1:8000/unknown
```

---

## Usage Example

```python
from bumble import Bumbel

def log_middleware(request):
    print(f"{request.request_method} {request.path_info}")

def auth_middleware(request):
    print("Checking request authorization...")

app = Bumbel(middlewares=[log_middleware])

# Static route
@app.get("/")
def home(req, res):
    res.send("200 OK", {"content": "Welcome to Bumble-B!"})

# Dynamic route with route-specific middleware
@app.get("/user/{id}", middlewares=[auth_middleware])
def get_user(req, res, id):
    res.send("200 OK", {"user_id": id, "queries": dict(req.queries)})

# Class-based route with HTML template rendering
@app.route("/users")
class User:
    def get(req, res):
        res.render("index", {"name": "Developer", "message": "Rendered by Bumble-B!"})

    def post(req, res):
        res.send("201 Created", {"content": "User created"})
```

---

## Engineering Notes & Current Limitations

Documenting known trade-offs made during this first milestone:

- **Routing with `parse`:** Placeholders like `{id}` can match across `/` segments (e.g., `/user/{id}` matches `/user/1/2` with `id="1/2"`). Overlapping dynamic patterns are evaluated linearly ($O(n)$) in registration order.
- **Template Engine:** `res.render()` does basic regex substitution without HTML escaping (not safe for untrusted input yet), template caching, loops, or conditionals. Calling `render()` with `context=None` currently needs a guard before iterating `context.items()`.
- **Request Parsing:** Query string parsing uses simple `.split('=')` and assumes `QUERY_STRING` is present in `environ`; URL decoding and request body (JSON/form) parsing via `wsgi.input` are not implemented yet.
- **Class-Based Handlers:** Class methods are currently invoked as unbound functions (`def get(req, res)` without `self`) rather than instantiating the class.
- **Middleware Model:** Middlewares currently run as pre-request hooks only—they cannot short-circuit a request (e.g., returning `401`) or post-process the response.
- **Decorator Return Values & Default Args:** Route decorators don't yet return the wrapped handler, and some `middlewares=[]` defaults should be switched to `None` to avoid shared mutable lists.

---

## Roadmap

- [ ] Replace `parse` with compiled **regex routing** (single-segment matching & typed params like `<int:id>`)
- [ ] Add `put`, `delete`, and `patch` decorator shortcuts alongside `get` and `post`
- [ ] Parse `wsgi.input` for JSON and form request bodies + URL-decode query strings safely (`urllib.parse`)
- [ ] Upgrade middleware to an onion/chain pipeline (pre-request, short-circuit, and post-response hooks)
- [ ] Add HTML escaping, safe `context=None` handling, and template directory configuration in `Response.render()`
- [ ] Support `self` binding for class-based route handlers
- [ ] Add automated unit tests with `pytest` and a small CLI / package layout
- [ ] Explore an **ASGI** adapter for `async`/`await` and WebSocket support
