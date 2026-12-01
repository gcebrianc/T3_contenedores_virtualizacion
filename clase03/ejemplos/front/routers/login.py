from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

import httpx
import os

from auth import create_access_token, verify_password
from models import User

BASE_URL_JWT= os.environ.get('BASE_URL_JWT', "http://127.0.0.1:8001")

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={
            "error": None,
        },
    )


@router.post("/api/token")
async def login(
    username: str = Form(...),
    password: str = Form(...),
):

    async with httpx.AsyncClient() as client:
        r = await client.post(
            BASE_URL_JWT+"/auth/login",
            json={
                "username": username,
                "password": password,
            }
        )

    if r.status_code != 200:
        return RedirectResponse("/login?error=1", status_code=401)

    jwt = r.json()["access_token"]

    print(f"JWT CONSEGUIDO: {jwt}")
    
    response = RedirectResponse("/character", status_code=303)

    response.set_cookie(
        key="access_token",
        value=jwt,
        httponly=True,
        secure=False,       
        samesite="lax",
        max_age=3600,
    )


    return response
