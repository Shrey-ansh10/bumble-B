from bumble import Bumbel
from response import Response

bumble = Bumbel()

@bumble.get('/user') # this is route decorator
def get_user(req, res): # this is the route handler fun
    res.send("200 OK", {"content": "Hi, welcome to my web app. !!! "})