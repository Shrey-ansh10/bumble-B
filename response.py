import re

# Defining response structure every user can use - Provides consistency and standard
class Response:
    def __init__(self, response_status_code: str = "404 NOT FOUND", header: list | None = None, body: dict | None = None) -> None:
        self.response_status_code = response_status_code
        self.header = header if header is not None else []
        self.body = body if body is not None else {"error":"404 Not found"}


    def send(self, response_status_code: str, content: dict) -> None:
        self.response_status_code = response_status_code
        self.header = [("Content-Type", "application/json")]

        if isinstance(content, dict):
            self.body = content
        else:
            self.body = {"content" : content}

    # Template enginer - minute example
    def render(self, template_name, context : dict | None = None): # context will be a dict o replace place holders in template file
        
        # take the file name and create a path to that file.
        # assume the file is HTML and in the same directory
        path = f'{template_name}.html'

        # open it
        with open(path, 'r') as fp:
            template = fp.read() # this is pointer to every char in the file

            for key, val in context.items():
                # now we will write a regex to replace the placeholders in template
                template = re.sub(r'{{\s*' # {{\s* tell to look for all empty spaces after {{ <-- START of the pattern
                                    + re.escape(key) # key replace the value found here with key <-- The thing to be replaced
                                    + r'\s*}}', # \s* implies to match empty space before '}}' <-- END of the pattern
                                    lambda _: str(val),
                                    template
                                    ) 

        self.header = [("Content-Type", "text/html")]
        self.body = template
        self.response_status_code = '200 OK'

