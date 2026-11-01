from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
import secrets
import string
from db import get_link, add_link, get_all

class LinkCreate(BaseModel):
    url: HttpUrl

app = FastAPI()

ALPHABET: str = string.ascii_letters + string.digits

def code_generator() -> str:
    while True:
        code = ''
        for _ in range(6):
            code += secrets.choice(ALPHABET)
        if get_link(code) is None:
            return code

@app.post('/links', status_code=201)
def create_url(link: LinkCreate):
    url = link.url
    str_url = str(url)
    code: str = code_generator()
    add_link(code, str_url)
    return {'code': code, 'url': str_url}

@app.get('/{code}')
def follow_link(code: str):
    link = get_link(code)
    if link:
        return RedirectResponse(url=link.url)
    raise HTTPException(status_code=404, detail='Link not found')

@app.get('/')
def home():
    all_links = get_all()
    return all_links