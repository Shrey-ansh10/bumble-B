import json
from response import Response

class Bumbel:
    def __init__(self) -> None:
        self.routes = dict() # create a dict to store all the routes

    # the function that server will always call and interact with
    def __call__(self, environ, start_response):

        request_method = environ["REQUEST_METHOD"] # GET
        route = environ["PATH_INFO"] # /user
        
        response = Response() # response object, this has a clearly defined structute

        if route in self.routes: # if route exist in our dict
            if request_method in self.routes[route]: # and method also exists
                if self.routes[route][request_method] is not None: # and the handler function is also present
                    
                    # call the handler function defined in example.py (i.e. get_user)
                    handler = self.routes[route][request_method] # take the handler function
                    handler(environ, response) # call it, pass in the 'environ' and 'response' object created above
            else:
                response.send("405 METHOD NOT ALLOWED", {"error": f"{request_method} not allowed on {route}"})
        else:
            response.send("404 NOT FOUND", {"error": "Route not found"})
            
        start_response(response.response_status_code, response.header) # this provides status code and response header back to the server
        
        response_body = json.dumps(response.body).encode('utf-8') # transform the response body and properly encode to bytes before sending to server
        return [response_body] # finally return the response body bytes to the server

    
    # defining routes decorator
    def get(self, path = None):    # get route decorator
        def wrapper(route_handler): # route_handler is 'get_user' function from example.py 
            # print(handler, path) # print the output to see in terminal
            
            # create a path variable
            path_name = path or f"/{route_handler.__name__}"
            
            # if the path is not available in the routes dictionary (defined in __init__), we add it.
            # adding with key as 'path_name'
            if path_name not in self.routes:
                self.routes[path_name] = {}
            
            # now we add GET method to that pathname dict, and it's value will be the handler function
            self.routes[path_name]['GET'] = route_handler
            # so self.routes defined in '__init__' above, will look like 
                    # self.routes = {
                    #   '/user' = {
                    #       'GET' : get_user
                    #   }
                    # }
            # print(self.routes)
        return wrapper