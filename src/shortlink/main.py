from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from clerk_backend_api import authenticate_request, AuthenticateRequestOptions
from pydantic import BaseModel, HttpUrl
import secrets
import string
from database.db import get_link, add_link, get_all, add_click, get_click, delete_link
import os
from dotenv import load_dotenv
import sentry_sdk

load_dotenv()

sentry_sdk.init(
    dsn=os.getenv("SENTRY_DSN"),
)

class LinkCreate(BaseModel):
    url: HttpUrl

app = FastAPI(
    title="Shortly API",
    description=(
        "URL shortening API with per-user links and click analytics. "
        "Protected endpoints require a Clerk session token "
        "(`Authorization: Bearer <token>`), which the Shortly frontend "
        "obtains after sign-in. The redirect endpoint `GET /{code}` is public."
    ),
    version="0.1.0",
)

ALPHABET: str = string.ascii_letters + string.digits

CLERK_SECRET_KEY: str | None = os.environ.get('CLERK_SECRET_KEY')

FRONTEND_ORIGIN: str | None = os.environ.get('FRONTEND_ORIGIN')

if not FRONTEND_ORIGIN:
    raise ValueError('FRONTEND_ORIGIN is missing!')

if not CLERK_SECRET_KEY:
    raise ValueError('CLERK_SECRET_KEY is missing!')


def code_generator() -> str:
    while True:
        code: str = ''
        for _ in range(6):
            code += secrets.choice(ALPHABET)
        if get_link(code) is None:
            return code

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_user_id(request: Request):
    state = authenticate_request(request, AuthenticateRequestOptions(
        secret_key=CLERK_SECRET_KEY,
        accepts_token=["session_token"],
        authorized_parties=[FRONTEND_ORIGIN], # type: ignore
        clock_skew_in_ms=10000
    ))

    if not state.is_signed_in:
        raise HTTPException(status_code=401, detail='Unauthorized')
    return state.payload["sub"] # type: ignore

@app.post('/links', status_code=201, tags=["Links"], summary="Create a short link")
def create_url(link: LinkCreate, user_id: str = Depends(get_user_id)) -> dict[str, str]:
    url = link.url
    str_url = str(url)
    code: str = code_generator()
    add_link(code, str_url, user_id)
    return {'code': code, 'url': str_url}

@app.get('/links', tags=["Links"], summary="List your links")
def get_all_links(user_id: str = Depends(get_user_id)):
    all_links = get_all(user_id)
    return all_links

@app.get('/stats/{code}', tags=["Analytics"], summary="Click statistics for a link")
def get_stat(code: str, user_id: str = Depends(get_user_id)):
    try:
        click = get_click(code, user_id)
        return click
    except ValueError as e:
        raise HTTPException(status_code=404, detail=e)

@app.get('/{code}', tags=["Redirect"], summary="Redirect to the original URL")
def follow_url(code: str, request: Request) -> RedirectResponse:
    link = get_link(code)
    referrer: str | None = request.headers.get('referer')
    user_agent: str | None = request.headers.get('user-agent')

    if link:
        add_click(found_link_id=link.id, referrer=referrer, user_agent=user_agent) # type: ignore
        return RedirectResponse(url=link.url)
    raise HTTPException(status_code=404, detail='Link Not Found!')

@app.delete('/links/{code}', tags=["Links"], summary="Delete a link")
def remove_url(code: str, user_id: str = Depends(get_user_id)) -> dict[str, str]:
    delete_link_success = delete_link(code, user_id)
    if delete_link_success:
        return {'message': 'Link and its history have been successfully deleted.'}
    raise HTTPException(status_code=404, detail='Link Not Found!')