from fastapi import APIRouter, Depends, Form, Request, Cookie
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from models import Pet, User

import os
import httpx

BASE_URL= os.environ.get('BASE_URL', "http://127.0.0.1:8000")

router = APIRouter()

templates = Jinja2Templates(
    directory="templates"
)


@router.get(
    "/character",
    response_class=HTMLResponse,
)
async def list_pets(
    request: Request,
    access_token: str | None = Cookie(default=None)
):

    print(f"Usamos el JWT conseguido {access_token}")

    async with httpx.AsyncClient() as client:
        response =  await client.get(
        BASE_URL+"/character/",
        headers={
            "Authorization": f"Bearer {access_token}"
        })

    characters = response.json()

    print(f"characters conseguidos {characters}")

    
    return templates.TemplateResponse(
        "characters.html",
        {
            "request": request,
            "characters": characters,
        }
    )


@router.get(
    "/character/create",
    response_class=HTMLResponse)
def new_pet_page(
    request: Request,
):
    return templates.TemplateResponse(
        "new.html",
        {
            "request": request
        },
    )

@router.post(
    "/character/create",
    response_class=HTMLResponse,
)
async def list_pets(
    request: Request,
    hitpoints: int = Form(...),
    num_lives: int = Form(...),
    damage_per_attack: int = Form(...),
    access_token: str | None = Cookie(default=None)
):

    async with httpx.AsyncClient() as client:
        response =  await client.post(
        BASE_URL+"/character/create",
        json={
                "hitpoints": hitpoints,
                "num_lives": num_lives,
                "damage_per_attack": damage_per_attack
        },
        headers={
            "Authorization": f"Bearer {access_token}"
        })

    response = RedirectResponse("/character", status_code=303)

    return response
