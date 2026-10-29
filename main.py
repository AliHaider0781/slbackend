from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
import secrets
import string

class LinkCreate(BaseModel):
    url: HttpUrl

app = FastAPI()

links: dict[str, str] = {}

ALPHABET: str = string.ascii_letters + string.digits

def code_generator() -> str:
    while True:
        code = ''
        for _ in range(6):
            code += secrets.choice(ALPHABET)
        if code not in links:
            return code

@app.post('/links', status_code=201)
def create_url(link: LinkCreate):
    url = link.url
    str_url = str(url)
    code = code_generator()
    links[code] = str_url
    return {'code': code, 'url': str_url}

@app.get('/{code}')
def follow_link(code: str):
    if code not in links:
        raise HTTPException(status_code=404, detail='Link not found')
    return RedirectResponse(url=links[code])

@app.get('/')
def home():
    return links