import json

class Bumbel:
    def __init__(self) -> None:
        self.routes = dict() # create a dict to store all the variables

    # the function that server will call
    def __call__(self, environ, start_response):
        print(f"\n \n \n THIS IS ENVIRON VAR -> \n{environ} \n\n\n<-Finished over here")

        # extract method and path
        request_method = environ["REQUEST_METHOD"] # GET
        route = environ["PATH_INFO"] # /user
        
        # call the route handler
        # handler = self.routes.get(route, {} # get route's value, and if it doesn't exist, return empty dict
        #             ).get(request_method) # get the value associated with that method - i.e. the function we want to run


        esponse = {}
        if route in self.routes: # if route exist in our dict
            if request_method in self.routes[route]:
                if self.routes[route][request_method] is not None:
                    
                    # 1. we call the handler function defined by developer in example.py
                    self.routes[route][request_method](environ, response) # pass in the environ(which is the request body) and response variable defined above
                    # note that response variable is a dictionary and hence it will be passed in as referenct to handler function

                    start_response(response["response_status_code"], response["response_header"]) # this is a call to the handler function. We assume the client will return appropriate response values. i.e. status, header and body

            else:
                response = {"response_status_code":"405 METHOD NOT ALLOWED",
                            "response_header":("Content-Type", "application/json"),
                            "resposne_body":{"error": f"{request_method} not allowed on {route}"}
                            }
        else:
            response = {"response_status_code":"404 NOT FOUND",
                        "response_header":("Content-Type", "application/json"),
                        "response_body":{"error": "Route not found"}
                        }

        response_body = json.dumps(response["response_body"]).encode('utf-8')
        return [response_body] # finally return the body

        # but right now at this point we ahve to depend on the client to build the response in proper format as we expect it.


    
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
            # return route_handler
        return wrapper 
    
            
    
    


