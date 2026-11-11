from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
import secrets
import string
from database.db import get_link, add_link, get_all, add_click, get_click, delete_link

class LinkCreate(BaseModel):
    url: HttpUrl

app = FastAPI()

ALPHABET: str = string.ascii_letters + string.digits

def code_generator() -> str:
    while True:
        code: str = ''
        for _ in range(6):
            code += secrets.choice(ALPHABET)
        if get_link(code) is None:
            return code

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post('/links', status_code=201)
def create_url(link: LinkCreate) -> dict[str, str]:
    url = link.url
    str_url = str(url)
    code: str = code_generator()
    add_link(code, str_url)
    return {'code': code, 'url': str_url}

@app.get('/')
def home():
    all_links = get_all()
    return all_links

@app.get('/stats/{code}')
def get_stat(code: str):
    click = get_click(code)
    if click:
        return click
    raise HTTPException(status_code=404, detail='No Click Found!')

@app.get('/{code}')
def follow_url(code: str, request: Request) -> RedirectResponse:
    link = get_link(code)
    referrer: str | None = request.headers.get('referer')
    user_agent: str | None = request.headers.get('user-agent')

    if link:
        add_click(found_link_id=link.id, referrer=referrer, user_agent=user_agent) # type: ignore
        return RedirectResponse(url=link.url)
    raise HTTPException(status_code=404, detail='Link Not Found!')

@app.delete('/links/{code}')
def remove_url(code: str) -> dict[str, str]:
    delete_link_success = delete_link(code)
    if delete_link_success:
        return {'message': 'Link and its history have been successfully deleted.'}
    raise HTTPException(status_code=404, detail='Link Not Found!')