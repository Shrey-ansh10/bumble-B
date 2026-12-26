from bumble import Bumbel
from response import Response

def global_middleware(request):
    print("This is a Global middleware")

bumble = Bumbel(middlewares=[global_middleware])

@bumble.get('/') # this is route decorator
def get_user(req, res): # this is the route handler fun
    res.send("200 OK", {"content": "Hi, welcome to my web app. !!! "})

@bumble.get('/users')
def get_user(req, res):
    res.send("200 OK", {"content": f"Users exist !!!"})

# dynamic route
@bumble.get('/user/{id}')
def get_user(req, res, id):
    res.send("200 OK", {"content": f"This is a User with id = {id}."})

@bumble.post('/user')
def get_user(req, res):
    res.send("200 OK", {"content": "You have sent a POST Request."})