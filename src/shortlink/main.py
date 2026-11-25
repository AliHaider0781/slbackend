from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from clerk_backend_api import authenticate_request, AuthenticateRequestOptions
from pydantic import BaseModel, HttpUrl
import secrets
import string
from database.db import get_link, add_link, get_all, add_click, get_click, delete_link
import os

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

def get_user_id(request: Request):
    state = authenticate_request(request, AuthenticateRequestOptions(
        secret_key=os.environ.get('CLERK_SECRET_KEY'),
        authorized_parties=["http://localhost:5173"],
        clock_skew_in_ms=10000
    ))

    if not state.is_signed_in:
        raise HTTPException(status_code=401, detail='Unauthorized')
    return state.payload["sub"] # type: ignore

@app.post('/links', status_code=201)
def create_url(link: LinkCreate, user_id: str = Depends(get_user_id)) -> dict[str, str]:
    url = link.url
    str_url = str(url)
    code: str = code_generator()
    add_link(code, str_url, user_id)
    return {'code': code, 'url': str_url}

@app.get('/links')
def get_all_links(user_id: str = Depends(get_user_id)):
    all_links = get_all(user_id)
    return all_links

@app.get('/stats/{code}')
def get_stat(code: str, user_id: str = Depends(get_user_id)):
    try:
        click = get_click(code, user_id)
        return click
    except ValueError as e:
        raise HTTPException(status_code=404, detail=e)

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
def remove_url(code: str, user_id: str = Depends(get_user_id)) -> dict[str, str]:
    delete_link_success = delete_link(code, user_id)
    if delete_link_success:
        return {'message': 'Link and its history have been successfully deleted.'}
    raise HTTPException(status_code=404, detail='Link Not Found!')