from bumble import Bumbel

bumble = Bumbel()

@bumble.get('/user') # this is route decorator
def get_user(req, res): # this is the route handler fun
    res.send(['hi','This is an web app.']) 