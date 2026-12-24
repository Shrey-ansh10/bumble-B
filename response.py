import json

# Defining response structure every user can use - Provides consistency and standard
class Response:
    def __init__(self, response_status_code: str = "404 NOT FOUND", header: list | None = None, body: dict = dict) -> None:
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