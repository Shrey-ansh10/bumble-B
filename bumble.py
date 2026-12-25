from importlib.util import _incompatible_extension_module_restrictions
import json
from response import Response
from parse import parse

class Bumbel:
    def __init__(self) -> None:
        self.routes = dict() # create a dict to store all the routes

    # the function that server will always call and interact with
    def __call__(self, environ, start_response):

        request_method = environ["REQUEST_METHOD"] # GET
        incoming_path = environ["PATH_INFO"] # url client hit on
        
        response = Response() # response object, this has a clearly defined structute

        # Handle Dynamic routes/paths
        # i.e. path params

        matched_path = None # this will be the path to match to after removing the path params
        path_params = {} # store path params

        if incoming_path in self.routes:
            matched_path = incoming_path
        else:
            # loop over available routes/paths in dict
            for path in self.routes: 
                match = parse(path, incoming_path) # match all available paths, and finds which path allows dynamic route -> i.e. the one that has /{id} or /user/{id} or something similar (if there is a dynamic path hit by user)
                # Note that in above:
                # registered_path -> /user/{id} in self.routes dictionary
                # incoming_path -> /user/123
                # therefore {'id' = '123'} <- this is what parse will extract for us, and store it as object in params var
                print(match)
                
                if match is not None: # id the above statement was able to extract params
                    matched_path = path # save this path from dict, to use later
                    path_params = match.named # e.g. {"id": "42"} for /user/42, {} for /
                    print(path_params)
                    break

        # this goes down - now we find the matched path in out registered route dict
        if matched_path is not None: # Now we don't search the exact incoming path, we did that in the loop above, here we just check if we found the route accepting dynamic request
            if request_method in self.routes[matched_path]: # check if method also exists
                if self.routes[matched_path][request_method] is not None: # check if the handler function is also present
                    
                    # call the handler function defined in example.py (i.e. get_user)
                    handler = self.routes[matched_path][request_method] # take the handler function
                    handler(environ, response, **path_params) # as 'path_params' is a dict, pass it as **kwargs
            else:
                response.send("405 METHOD NOT ALLOWED", {"error": f"{request_method} not allowed on {incoming_path}"})
        else:
            response.send("404 NOT FOUND", {"error": "Route not found"})
            
        start_response(response.response_status_code, response.header)
        
        response_body = json.dumps(response.body).encode('utf-8')
        return [response_body] # finally return the response body bytes to the server

    
    # # defining routes decorator - KEEPING THIS FOR REFERENCE
    # def get(self, path = None):    # get route decorator
    #     def wrapper(route_handler): # route_handler is 'get_user' function from example.py 
    #         # print(handler, path) # print the output to see in terminal
            
    #         # create a path variable
    #         path_name = path or f"/{route_handler.__name__}"
            
    #         # if the path is not available in the routes dictionary (defined in __init__), we add it.
    #         # adding with key as 'path_name'
    #         if path_name not in self.routes:
    #             self.routes[path_name] = {}
            
    #         # now we add GET method to that pathname dict, and it's value will be the handler function
    #         self.routes[path_name]['GET'] = route_handler
    #         # so self.routes defined in '__init__' above, will look like 
    #                 # self.routes = {
    #                 #   '/user' = {
    #                 #       'GET' : get_user
    #                 #   }
    #                 # }
    #         # print(self.routes)
    #     return wrapper


    # That was about one route, but we can't create all routes like that as it violate DRY principle.
    # Therefore we define a common function that does all the common work for us and we call this function for route warppers

    def router(self, path, handler, method_name):
        # all steps will be same as what's done in get decorater above.

        path_name = path or f"/{handler.__name__}"

        if path_name not in self.routes:
            self.routes[path_name] = {}

        self.routes[path_name][method_name] = handler
        return handler
            

    # Now this router will be used to create routes

    def get(self, path=None):
        def wrapper(route_handler):
            self.router(path, route_handler, 'GET')
        return wrapper

    def post(self, path=None):
        def wrapper(route_handler):
            self.router(path, route_handler, 'POST')
        return wrapper
