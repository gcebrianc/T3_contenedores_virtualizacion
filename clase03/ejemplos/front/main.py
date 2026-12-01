from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from routers import login, characters

app = FastAPI(
    title="Pet API",
    version="1.0.0",
)

app.include_router(login.router)
app.include_router(characters.router)

@app.get("/")
def root():
    return RedirectResponse("/login")
