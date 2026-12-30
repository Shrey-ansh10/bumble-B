from bumble import Bumbel
from response import Response

def global_middleware(request):
    print("This is a Global middleware")

def local_middleware(request):
    print("This is a route specific middleware.")

bumble = Bumbel()

@bumble.get('/') # this is route decorator
def get_user(req, res): # this is the route handler fun
    res.send("200 OK", {"content": "Hi, welcome to my web app. !!! "})

# @bumble.get('/users')
# def get_user(req, res):
#     res.send("200 OK", {"content": f"Users exist !!!"})

# dynamic route
@bumble.get('/user/{id}', middlewares=[local_middleware])
def get_user(req, res, id):
    res.send("200 OK", {"content": f"This is a User with id = {id}."})

@bumble.post('/user/{id}', middlewares=[local_middleware])
def get_user(req, res, id):
    res.send("200 OK", {"content": f"You have sent a POST Request to create a user with id={id}."})


# class based routing - instead of applying a route decorator on a function, we apply it on class
@bumble.route("/users", middlewares=[])
class User:
    def get(req, res): # make sure to comment out other route above
        # res.send("200 OK", {"content": "You've hit the endpoint made via class based routing."})
        res.render("index", {"name" : "Awesome", "message" : "This is a template rendered by the BUMBLE-B. It's a very new python framework for building backend application. \nIt's currently in it's very early stage. Still we hope you like it."})

    def post(req, res):
        res.send("200 OK", {"content": "You have sent a POST Request to route created using class based routing."}) 

