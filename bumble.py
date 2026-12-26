from email.errors import FirstHeaderLineIsContinuationDefect
from multiprocessing.sharedctypes import Value
from importlib.util import _incompatible_extension_module_restrictions
import json
from response import Response
from parse import parse
import types

class Bumbel:
    def __init__(self, middlewares=[]) -> None:
        self.routes = dict() # create a dict to store all the routes
        self.middlewares = middlewares
        self.route_specific_middlewares = dict()

    # the function that server will always call and interact with
    def __call__(self, environ, start_response):
        for middleware in self.middlewares:
            if isinstance(middleware, types.FunctionType):
                middleware(environ)
            else:
                raise ValueError("Middleware should be a function")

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
            for path in self.routes: 
                match = parse(path, incoming_path)
                print(match)
                
                if match is not None:
                    matched_path = path
                    path_params = match.named
                    print(path_params)
                    break


        if matched_path is not None:
            if request_method in self.routes[matched_path]:
                if self.routes[matched_path][request_method] is not None:
                    
                    # before executing any route we execute all the middlewares on that route
                    route_middleware_list = self.route_specific_middlewares[matched_path][request_method]
                    
                    for mw in route_middleware_list:
                        if isinstance(mw, types.FunctionType):
                            mw(environ)
                        else:
                            raise ValueError("Pass only function as middleware.")

                    handler = self.routes[matched_path][request_method]
                    handler(environ, response, **path_params)
            else:
                response.send("405 METHOD NOT ALLOWED", {"error": f"{request_method} not allowed on {incoming_path}"})
        else:
            response.send("404 NOT FOUND", {"error": "Route not found"})
            
        start_response(response.response_status_code, response.header)
        
        response_body = json.dumps(response.body).encode('utf-8')
        return [response_body] # finally return the response body bytes to the server

    
    def router(self, path, handler, method_name, route_middlewares):
        path_name = path or f"/{handler.__name__}"

        if path_name not in self.routes:
            self.routes[path_name] = {}

        self.routes[path_name][method_name] = handler

        # MIDDLEWARE
        # {
        #   'users' : { 
        #               'GET': [middleware_1, middleware_2]
        #               'POST' : [middleware_A, middleware_B, middleware_C]
        #              }
        #   'user/{id}' : {
        #                   'GET' : [middleware]
        #                 }
        # 
        # }
        
        if path_name not in self.route_specific_middlewares:
            self.route_specific_middlewares[path_name] = {}

        self.route_specific_middlewares[path_name][method_name] = route_middlewares
        
        return handler

    # The above router will be used to create routes

    def get(self, path=None, middlewares=[]):
        def wrapper(route_handler):
            self.router(path, route_handler, 'GET', middlewares)
        return wrapper

    def post(self, path=None, middlewares=[]):
        def wrapper(route_handler):
            self.router(path, route_handler, 'POST', middlewares)
        return wrapper
