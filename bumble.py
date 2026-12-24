import json
from response import Response

class Bumbel:
    def __init__(self) -> None:
        self.routes = dict() # create a dict to store all the variables

    # the function that server will always call and interact with
    def __call__(self, environ, start_response):
        # print(f"\n \n \n THIS IS ENVIRON VAR -> \n{environ} \n\n\n<-Finished over here")

        # Extract METHOD and PATH (api route) form the request
        request_method = environ["REQUEST_METHOD"] # GET
        route = environ["PATH_INFO"] # /user
        
        # call the route handler
        # handler = self.routes.get(route, {} # get route's value, and if it doesn't exist, return empty dict
        #             ).get(request_method) # get the value associated with that method - i.e. the function we want to run


        # response = {} # Instead of creating a disct here, now we use the Response class we defined in Response.py
        response = Response() # this has a clearly defined structute

        if route in self.routes: # if route exist in our dict
            if request_method in self.routes[route]: # and method also exists
                if self.routes[route][request_method] is not None: # and the handler function is also present
                    
                    # 1. we call the handler function defined by developer in example.py - passing in the variables that server provided
                    self.routes[route][request_method](environ, response) # pass in the environ var (-> which is the request body) and response variable defined above
                    # note that response variable is a dictionary and hence it will be passed in as reference to handler function
                    # or the response object's reference will be passed will be passed
            else: # id the method doesn't exist

                # as we're using object now - we just set the object's data members to appropriate values
                response.response_status_code = "405 METHOD NOT ALLOWED"
                response.body = {"error": f"{request_method} not allowed on {route}"}
                
                # define response with respective error status and message - done when we were defining the dict
                # response = {"response_status_code":,
                #             "response_header":("Content-Type", "application/json"),
                #             "response_body":{"error": f"{request_method} not allowed on {route}"}
                #             }
        else: # if the path/route doesn't exist

            response.response_status_code = "404 NOT FOUND"
            response.body = {"error": "Route not found"}
            
            # define response with respective error status and message 
                # done when we were defining the dict
            # response = {"response_status_code":"404 NOT FOUND",
            #             "response_header":("Content-Type", "application/json"),
            #             "response_body":{"error": "Route not found"}
            #             }

        # finally call the start_response method with the proper input params
        # -> we get those params from the 'response object', once the response object is properly created by handler on the route
        start_response(response.response_status_code, response.header) # this provides status code and response header back to the server
        response_body = json.dumps(response.body).encode('utf-8') # transform the response body and properly encode to bytes before sending to server
        return [response_body] # finally return the response body to the server in bytes

        # but right now at this point we have to depend on the client to build the response in proper format as we expect it.
        # Therefore we define a class called Response in a seperate file -> Response.py
        # it will provide client will consistent structure which can then be sent to server back


    
    # defining routes decorator
    def get(self, path = None):    # get route decorator
        def wrapper(route_handler):
            # print(handler, path) # print the output to see in terminal
            
            # create a path variable
            path_name = path or f"/{route_handler.__name__}"
            
            # if the path is not available in the routes dictionary, we add it
            # hence we're creating a new dict with key as whatever is in path_name
            if path_name not in self.routes:
                self.routes[path_name] = {}
            
            # now we add a method to that pathname and it's value will be the handler function !!?
            self.routes[path_name]['GET'] = route_handler
            print(self.routes)
        return wrapper 