from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
import secrets
import string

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

@app.get('/{code}')
def follow_link(code: str):
    if code not in links:
        raise HTTPException(status_code=404, detail='Link not found')
    return RedirectResponse(url=links[code])