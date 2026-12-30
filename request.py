from collections import defaultdict

class Request:
    def __init__(self, environ):
        self.queries = defaultdict()

        # loop over the environ and make all it's variables a data-member(i.e. attribtes) of this class.
        for key, val in environ.items():
            setattr(self, key.replace('.', '_').lower(), val)

        # query string param is present in the incoming request, we will filter it and store the key and value in the queries variable dictionary defined in this class
        
        # if it contains a string
        if self.query_string: # Query string will look -> "id=123&name=paul"
            query_params_pairs = self.query_string.split('&') # this produce a list
            # Now we have -> query_params_pairs = ["id=123", "name=paul"]
            for one_query_param_pair in query_params_pairs:
                key, val = one_query_param_pair.split('=') # key = id, val=123
                self.queries[key] = val # set values in the dict
                # {
                #     id : 123
                #     name : 'paul'
                # }
            
            print(f"\n{self.queries}\n")

        
        



