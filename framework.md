# Before I proceed to build a web framework (simpler one), a few things to revise and learn.

# Understanding each : *Web Servers*, *WSGI*, and *Web Frameworks*

## Overview: How a Backend Request Works

First, we need to understand what a web server actually does.
 
1. At a high level, it receives an HTTP request from a client and forwards it to a backend application. 
2. The application performs what the request asks for and prepares a response, which the server then sends back to the client. 

( Many smaller steps happen throughout this process—and handling those cleanly is the job of our backend framework. )

**Request–Response Process:**

```text
Client ──(HTTP Request)──▶ Web Server ──▶ Python App
Client ◀─(HTTP Response)── Web Server ◀── Python App (prepares response)
```

In short, the ***web server acts as a middleman*** whose primary job is to manage network connections and serve the client by passing information back and forth.

However, a raw HTTP web server and a Python web application don't naturally speak the same language. That is the exact problem **WSGI** (*Web Server Gateway Interface*, defined in [PEP 3333](https://peps.python.org/pep-3333/)) solves.

---

## 1. What Exactly Is WSGI?

**WSGI** stands for **Web Server Gateway Interface**.

It is a standardized interface between a Python web server and a Python web application.

The important distinction is:
- It is **not** a web framework.
- It is **not** a web server.
- It is **not** merely a guideline for building frameworks.
- It **is** a specification that defines how a Python web server and a Python web application communicate.

Think of it as a **communication contract**.

---

## 2. Why Do We Need WSGI?

Let's say you build a web application using Python. You have two separate components:

1. **Web server:** Receives raw HTTP requests from clients over the network and sends back HTTP responses.
2. **Web application:** Contains your business logic, processes requests, and generates responses.

![WSGI Request-Response Flow](images/image.png)

Now, here's the problem WSGI solves.

Imagine there were no standard interface:
- One Python web server expects your application to have a particular function signature.
- Another expects a completely different function signature or class structure.
- Another expects a different way of passing request information and receiving responses.

Without a standard, you would have to write custom integration code for every server—and switching servers would mean rewriting parts of your application.

**WSGI solves this by standardizing the communication:**
- Any WSGI-compatible server (e.g., Gunicorn, uWSGI, Waitress) can run any WSGI-compatible application or framework (e.g., Flask, Django, or our custom framework).

This decoupling is the main idea behind WSGI.

---

## 3. What Does the WSGI Interface Actually Look Like?

This is where things get interesting. WSGI defines a very simple application interface.

A WSGI application is simply a **callable** (a function, or a class instance implementing `__call__`) that accepts two arguments:

```python
def application(environ, start_response):
    ...
```

Let's understand both arguments and the return value.

### 1. `environ`

A Python dictionary populated by the server containing all details about the incoming HTTP request and server environment.

For example:

```python
{
    "REQUEST_METHOD": "GET",
    "PATH_INFO": "/users",
    "QUERY_STRING": "id=10",
    "SERVER_NAME": "localhost",
    "SERVER_PORT": "8000",
    "CONTENT_TYPE": "application/json",
    "CONTENT_LENGTH": "0",
    "HTTP_ACCEPT": "*/*",
    "wsgi.input": <io.BufferedReader>,   # Stream for reading the request body
    "wsgi.errors": <io.TextIOWrapper>,   # Stream for writing error logs
}
```

It provides the application with everything it needs to inspect the incoming request.

### 2. `start_response`

A callback function provided by the server. Your application must call it **before** returning the response body in order to set the HTTP status line and response headers.

For example:

```python
start_response(
    "200 OK",
    [
        ("Content-Type", "text/plain"),
    ],
)
```

### 3. Return Value (Response Body)

Finally, your application returns an **iterable of byte strings** (`bytes`) representing the response body.

Putting it all together, here is a complete minimal WSGI application:

```python
def application(environ, start_response):
    start_response(
        "200 OK",
        [("Content-Type", "text/plain; charset=utf-8")],
    )
    return [b"Hello World"]
```

That's a valid WSGI application!

Notice the flow of control:
- The **server** calls your application callable.
- Your **application** receives request metadata and body stream through `environ`.
- Your **application** sends the HTTP status and headers via `start_response`.
- Your **application** returns the response body as an iterable of `bytes`.

That's the entire WSGI contract.

---

## 4. How Do We Run a WSGI Application? (WSGI Servers)

Because WSGI is just an interface, we need a **WSGI server** to listen on a network socket, parse raw HTTP bytes into the `environ` dictionary, invoke our `application` callable, and send the resulting HTTP response back over the network.

Common WSGI servers include:
- **`wsgiref`:** Built into Python's standard library (great for local learning and testing, not for production).
- **Gunicorn:** Popular production-grade pre-fork WSGI server on Unix.
- **Waitress:** Pure-Python production WSGI server that runs on Unix and Windows.
- **uWSGI:** High-performance, feature-rich application server.

You can run the minimal WSGI app above right away using Python's built-in `wsgiref`:

```python
from wsgiref.simple_server import make_server


def application(environ, start_response):
    start_response("200 OK", [("Content-Type", "text/plain; charset=utf-8")])
    return [b"Hello World"]


if __name__ == "__main__":
    with make_server("localhost", 8000, application) as server:
        print("Serving on http://localhost:8000...")
        server.serve_forever()
```

Or in production with Gunicorn (assuming the code lives in `app.py`):

```bash
gunicorn app:application --bind 127.0.0.1:8000
```

Notice that the application code does not change at all regardless of which server runs it.

---

## 5. Where Does a Web Framework Fit In?

<!-- From frame_work.py (lines 24-28) — draft notes: -->
Yea, but that's confusing — where is our framework needed in all this? That's the question I had.

So this WSGI function (`app(environ, start_response)`) will be the **backbone of our Framework**:
- The server will call that function.
- The first parameter (`environ`) will be passed to the framework function, and the request will be prepared.
- The appropriate response with status and headers will be sent back by the framework by invoking `start_response()` and passing in those two things (status and headers).
- The function will finally return an iterable containing the response body.

<!-- ===================================================================== -->
<!-- YOUR SPACE: Write / expand your thoughts here in your own words!      -->
1. The server receives an HTTP request.

For example:
```bash
GET /users HTTP/1.1
Host: localhost:8000
```

2. The server calls your framework's application callable.

It passes environ, which contains the request information.

```python
application(environ, start_response):
```

Your framework now has access to the incoming request information.

3. Your framework processes the request.

This is where your framework does its work:
- Identifies the HTTP method and URL.
- Finds the appropriate route.
- Executes the corresponding handler.
- Prepares the response.
For example, perhaps the request is GET /users, and your framework finds the registered /users handler.


4. Your framework communicates the response status and headers.

It invokes the start_response callable provided by the server.

```python
start_response(
    "200 OK",
    header=[
        ("Content-Type", "application/json")
    ]
)
```

5. Your framework returns the response body.
```python
return [b'{"users": ["John", "Jane"]}']
```

The server takes care of transmitting the response to the client.

Here's the complete picture

![WSGI Framework Lifecycle](images/image-1.png)

More precisely, our framework does two separate things:
- Calls 'start_response()' to provide the status and headers.
- Returns an iterable containing the response body.
The server coordinates these and sends the actual HTTP response to the client.

Also, start_response doesn't itself send the headers over the network. It communicates them to the server.

So to answer "Why our framework is needed?"
- The answer is that the WSGI server doesn't know anything about our framework's *routing, decorators, middleware, or business logic.*

- It only knows how to invoke a WSGI application.

- Our framework provides all those higher-level abstractions.

- That's precisely why the WSGI interface is useful.

- We're essentially building the layer that sits between the server and the developer's application code.

And yes, application(environ, start_response) is the entry point (the backbone) of our WSGI framework.

<!-- ===================================================================== -->

### Why Not Just Use Raw WSGI Directly?

Imagine building a real application using **only** raw WSGI. For every single endpoint, you would manually have to:
- Read `environ["PATH_INFO"]` and `environ["REQUEST_METHOD"]` and write giant `if/elif` blocks to route URLs and extract dynamic path parameters (like `/users/42`).
- Parse raw query strings (`QUERY_STRING`), cookies (`HTTP_COOKIE`), and headers (`HTTP_*`).
- Read raw bytes from `environ["wsgi.input"]` using `CONTENT_LENGTH` and deserialize JSON or form data.
- Manually format status strings (`"200 OK"`, `"404 Not Found"`), build header tuples, and encode response strings or dicts into `bytes`.
- Handle uncaught exceptions so the server returns clean `500 Internal Server Error` or `404 Not Found` responses instead of crashing.

A **web framework** sits directly on top of WSGI to handle all of this plumbing for you. In Python, a framework's main app object is typically a class that implements `__call__(self, environ, start_response)` so it behaves as a valid WSGI callable:

```python
class MyFramework:
    def __init__(self):
        self.routes = {}

    def route(self, path):
        def wrapper(handler):
            self.routes[path] = handler
            return handler
        return wrapper

    def __call__(self, environ, start_response):
        # 1. Build a clean Request object from `environ`
        path = environ.get("PATH_INFO", "/")

        # 2. Match the route and call the user's handler
        handler = self.routes.get(path)
        if handler is not None:
            body = handler()
            status = "200 OK"
        else:
            body = "Not Found"
            status = "404 Not Found"

        # 3. Send status/headers via `start_response` and return bytes
        start_response(status, [("Content-Type", "text/plain; charset=utf-8")])
        return [body.encode("utf-8")]
```

### Core Responsibilities Our Framework Needs to Handle

To turn that minimal skeleton into a usable backend framework, here are the smaller pieces we need to build:
1. **Request Abstraction:** Wrap `environ` into an ergonomic `Request` object (method, path, headers, query params, JSON/body parsing, cookies).
2. **Response Abstraction:** Provide a `Response` object (status codes, headers, JSON/HTML/text serialization) that translates cleanly back to `start_response` and byte iterables.
3. **Routing:** Match static paths (`/users`), dynamic parameters (`/users/{id}`), and HTTP methods (`GET`, `POST`, `PUT`, `DELETE`) to handler functions or classes.
4. **Middleware:** Allow pre-processing requests and post-processing responses (e.g., logging, authentication, CORS).
5. **Exception & Error Handling:** Catch errors gracefully and return structured HTTP error responses (`404`, `405`, `500`, custom exceptions).

---

## 6. One More Thing: WSGI vs. ASGI

You will probably encounter **ASGI** while researching Python web frameworks, especially because modern async frameworks like FastAPI use it.

| Feature | WSGI | ASGI |
| :--- | :--- | :--- |
| **Full form** | Web Server Gateway Interface | Asynchronous Server Gateway Interface |
| **Execution model** | Synchronous | Asynchronous (also supports sync via threads) |
| **Interface signature** | `def app(environ, start_response)` (2 args) | `async def app(scope, receive, send)` (3 args) |
| **WebSockets & SSE** | Not natively supported | Natively supported |
| **Common servers** | Gunicorn, uWSGI, Waitress | Uvicorn, Hypercorn, Daphne |
| **Common frameworks** | Flask, Django (traditional), Bottle | FastAPI, Starlette, Quart, Django (ASGI) |

**The important distinction:**
- **WSGI** was designed around synchronous, single request–response HTTP handling.
- **ASGI** extends the gateway concept to support `async`/`await`, long-lived connections, streaming events, and protocols like WebSockets.

You don't need to worry about ASGI just yet—understanding and building on WSGI first makes ASGI much easier to grasp later.

---

## Summary: Three Separate Concepts

Keep these three layers distinct in your mental model:

1. **Web Server:** Handles network sockets, incoming HTTP connections, and direct communication with clients.
2. **WSGI:** Defines the standard contract through which a Python web server communicates with a Python application.
3. **Web Framework:** Implements the WSGI contract and provides developer-friendly abstractions such as routing, middleware, request parsing, and response generation.

> **Key Takeaway:** A Python web framework doesn't need to implement its own HTTP web server. It simply implements the WSGI callable interface and lets any existing WSGI server run it—one of the cleanest and most modular aspects of Python's web ecosystem.
