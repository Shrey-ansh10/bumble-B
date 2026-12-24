from bumble import Bumbel
from response import Response

bumble = Bumbel()

@bumble.get('/user') # this is route decorator
def get_user(req, res): # this is the route handler fun
    # in the response variable, we will insert the following keys with values so that a response body can be formed
    # res["response_status_code"] = "200 OK"
    # res["response_header"] = []
    # res["response_body"] = {"text" : "Hi, This is an web app."}

    # the above response variable will look like

    # res = {
    #         "status_code" : "200 OK",
    #         "response_header" : "",
    #         "response_body" : ""
    #  }


    # I was able to put in those value in response variable cos I know that it's a dict, and also I am responsible. 
    # But it's very ambiguous for developers to use our framework where they have to mention thing in that manner 
    # Better way to do it is to provide the users with a structure they can use and just put the value. 

    # Therefore we define a Response.py file with the structure of resposne, which the user will use in their app.
    # That brings consistency and clarity for user

    # res.status_code = "200 OK"
    # res.header = []
    # res.body = {"content": "Hi, welcome to my web app. !!! "}

    # Even better now we have he functionality in object to set the status, header and body of object.
    # it will later be used directly by accessing the same data member of the object in '__call__' function
    res.send("200 OK", {"content": "Hi, welcome to my web app. !!! "})