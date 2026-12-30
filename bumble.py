import inspect
import json
from response import Response
from parse import parse
import types
from request import Request

SUPPORTED_REQ_METHODS = {'GET', 'POST', 'PUT', 'DELETE', 'PATCH'}

class Bumbel:
    def __init__(self, middlewares=[]) -> None:
        self.routes = dict() # create a dict to store all the routes
        self.middlewares = middlewares
        self.route_specific_middlewares = dict()

    # the function that server will always call and interact with
    def __call__(self, environ, start_response):
        request = Request(environ)

        for middleware in self.middlewares:
            if isinstance(middleware, types.FunctionType):
                middleware(request)
            else:
                raise ValueError("Middleware should be a function")

        request_method = request.request_method #environ["REQUEST_METHOD"] # GET
        incoming_path = request.path_info   #environ["PATH_INFO"] # url client hit on
        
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
                # print(match)
                
                if match is not None:
                    matched_path = path
                    path_params = match.named
                    # print(path_params)
                    break


        if matched_path is not None:
            if request_method in self.routes[matched_path]:
                if self.routes[matched_path][request_method] is not None:
                    
                    # before executing any route we execute all the middlewares on that route
                    route_middleware_list = self.route_specific_middlewares[matched_path][request_method]
                    
                    for mw in route_middleware_list:
                        if isinstance(mw, types.FunctionType):
                            mw(request)
                        else:
                            raise ValueError("Pass only function as middleware.")

                    handler = self.routes[matched_path][request_method]
                    handler(request, response, **path_params)
            else:
                response.send("405 METHOD NOT ALLOWED", {"error": f"{request_method} not allowed on {incoming_path}"})
        else:
            response.send("404 NOT FOUND", {"error": "Route not found"})
            
        start_response(response.response_status_code, response.header)
        
        # after the template engine, check if content is html or json before returning
        if isinstance(response.body, bytes):
            response_body = response.body
        elif isinstance(response.body, str):
            response_body = response.body.encode("utf-8")
        else:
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


    # following function will be used for class based routing
    def route(self, path=None, middlewares=[]):
        def wrapper(handler): # handler is a class over here
            if isinstance(handler, type):
                # As handler is a class, we will need all the functions of this class
                # So we can collect all the function of that class
                # And then filter the default function with dunder, from the user defined functions
                class_members = inspect.getmembers(
                                    handler, # first param is the handler(a class)
                                    lambda x : inspect.isfunction(x) and # second param is the filter
                                                not (x.__name__.startswith("__") and x.__name__.endswith("__")) and
                                                x.__name__.upper() in SUPPORTED_REQ_METHODS
                                )
                # print(class_members)

                # now we loop over the class_members
                for fn_name, fn_handler in class_members:
                    self.router(path or f"/{handler.__name__}", fn_handler, fn_name.upper(), middlewares)

            else:
                raise ValueError("Route can only be used for classes.") 
        return wrapper
        