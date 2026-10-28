from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse

links: dict[str, str] = {
    'google': 'https://www.google.com',
    'bing': 'https://www.bing.com'
}

app = FastAPI()

@app.get('/{code}')
def follow_link(code: str):
    if code not in links:
        raise HTTPException(status_code=404, detail='Link not found')
    return RedirectResponse(url=links[code])