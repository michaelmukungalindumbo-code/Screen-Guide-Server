class HTMLResponse:
    def __init__(self, content="", status_code=200): self.body = content; self.status_code = status_code
class JSONResponse:
    def __init__(self, content=None, status_code=200): self.body = content; self.status_code = status_code
class Response:   # 1.28.3: a picture in live help
    def __init__(self, content=b"", media_type="", headers=None, status_code=200): self.body = content; self.media_type = media_type; self.headers = headers or {}; self.status_code = status_code
