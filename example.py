from bumble import Bumbel

bumble = Bumbel()

@bumble.get('/user') # this is route decorator
def get_user(req, res): # this is the route handler fun
    # the in commit response variable, we will insert the following keys with values so that a response body can be formed
    res["response_status_code"] = "200 OK"
    res["response_header"] = ""
    res["response_body"] = "Hi, This is an web app." 
    # response variable will look like
    # res = {
    # "status_code" : "200 OK",
    # "response_header" : "",
    # "response_body" : []
    #  }
    return res  