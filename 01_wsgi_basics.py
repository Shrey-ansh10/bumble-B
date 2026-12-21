# so here's how we start.

# We define a callable as per tht WSGI standards

# WSGI defines a very simple application interface.
# A WSGI application is a callable (usually a Python function) that accepts two arguments:

# so this is a wsgi application interface that the server and backend application will use to communicate. 
def app(environ, start_response):
    # 'environ' is a DICTIONARY containing information about the incoming HTTP request.
    # 'start_response' is a CALLABLE FUNCTION provided by the server. Our application calls it to communicate the HTTP response status and headers.

    # as this is a function, we will pass in the response and that function will tell the server about the response status and header.
    start_response(
        "200 OK", # response status
        [("Content-Type", "text/plain")] # response header
    )
    
    # Finally our application returns an iterable containing the response body.
    return [b"Hello World"]

# -------------------------------------------------

# Yea but that's confusing, where is our framework needed in all this ? - that's the question I had. 
# 
# That WSGI `app(environ, start_response)` function IS the backbone (entry
# point) of our framework. Here is the step-by-step lifecycle:

# 1. [Server -> Framework]
#    The WSGI server calls our framework's WSGI function.

# 2. [Framework: Parse Request]
#    From the 1st argument (`environ`), the framework extracts useful info:
#      - HTTP version  (`SERVER_PROTOCOL`)
#      - HTTP method   (`REQUEST_METHOD`)
#      - URL path      (`PATH_INFO`)

# 3. [Framework -> Route Handler]
#    Based on the method and path, the framework routes the request to the right backend handler, which prepares the response.

# 4. [Framework -> Server: Send Headers]
#     The framework calls the 2nd argument (`start_response(status, headers)`) to hand the response status and headers back to the server.
# 
# 5. [Framework -> Server: Return Body]
#    Finally, the function returns an iterable of bytes (the response body).

# ---------------------------------------------------

# So let's build a basic demo to see the flow.set

# suppose this is the request our web server provides to our framework
http_request ={
    "REQUEST_METHOD": "GET",
    "PATH_INFO": "/user",
    # "QUERY_STRING": "id=10",
    # "SERVER_NAME": "localhost",
    # "SERVER_PORT": "8000",
    # "CONTENT_TYPE": "application/json",
    # "CONTENT_LENGTH": "0",
    # "HTTP_ACCEPT": "*/*",
    # "wsgi.input": <io.BufferedReader>,   # Stream for reading the request body
    # "wsgi.errors": <io.TextIOWrapper>,   # Stream for writing error logs
}

# backend application code
def backend(method, path):
    if method == 'GET':
        if path == '/user':
            user = {"name": "Christopher",
                    "Occupation" : "Namchi movie director",
                    "Movies":   ["Parmanu bum banane ki katha - OPPENHEIMER", "Brahamand ke par ka safar - INTERSTELLAR", "INCEPTION - Sapno ki geheraiome"]}
            
            return {"response_status":"200 ok",
                    "response_header":("Content-Type", "application/json"),
                    "response_body":user 
                    }
        else:
            return {"response_status":"404 NOT FOUND",
                    "response_header":("Content-Type", "application/json"),
                    "response_body":{"error": "Route not found"}
                    }
    else:
        return {"response_status":"405 METHOD NOT ALLOWED",
                "response_header":("Content-Type", "application/json"),
                "response_body":{"error": f"{method} not allowed on {path}"}
                }

import json
# framework type middleware as per the WSGI Contract - to which the server will communicate.
def WSGI_INTERFACE(http_request, start_response):
    # based on pretext of structure of http_request from above, we extract the info from it
    method = http_request["REQUEST_METHOD"]
    path = http_request["PATH_INFO"]

    # now we call the backend implementation
    response = backend(method, path)

    # call this function to send the status and header to the server
    start_response(
        response["response_status"],
        [response["response_header"]] # mention response body's content type
    )

    # finally send the response body
    # first convert the response body to bytes
    response_body_bytes = json.dumps(response["response_body"]).encode('utf-8') 
    return [response_body_bytes] # send the iterable of bytes


# Simulate what the Web Server provides as the 2nd argument:
def mock_start_response(status, headers):
    print("\nServer received status :", status)
    print("Server received headers:", headers, '\n')


# Simulate the Web Server calling our Framework's WSGI entry point:
body = WSGI_INTERFACE(http_request, mock_start_response)
print("Server received body   :", body, '\n')




from wsgiref import simple_server

# make_server() only CREATES the server object — you must call .serve_forever() to start listening!
with simple_server.make_server("localhost", 8000, WSGI_INTERFACE) as server:
    print("Serving on http://localhost:8000/user (Press Ctrl+C to stop)")
    server.serve_forever()