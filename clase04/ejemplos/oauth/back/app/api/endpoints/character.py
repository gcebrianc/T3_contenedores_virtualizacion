from fastapi import APIRouter, Depends, HTTPException
from typing import Dict
from schema.character import CharacterCreate
from models.character import Character
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import uuid
import os
import pymongo
import httpx
from jose import jwt, jwk
from jose.exceptions import JWTError

router = APIRouter()

# MongoDB setup
mongo_uri = os.environ.get('MONGO_URI', "mongodb://localhost:27017/")
client = pymongo.MongoClient(mongo_uri)
db = client["mydatabase"]
collection = db["characters"]
client.server_info()

# Keycloak
KEYCLOAK_URL = os.getenv("KEYCLOAK_URL", "http://localhost:8080")
KEYCLOAK_REALM = os.getenv("KEYCLOAK_REALM", "characters")

ISSUER = f"{KEYCLOAK_URL}/realms/{KEYCLOAK_REALM}"
JWKS_URL = f"{ISSUER}/protocol/openid-connect/certs"


async def decode_token(token: str):
    try:
        async with httpx.AsyncClient() as client:
            response =  await client.get(
            JWKS_URL)

        if response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Unable to retrieve Keycloak public keys"
            )

        jwks = response.json()

        header = jwt.get_unverified_header(token)
        kid = header.get("kid")
        alg = header.get("alg")

        if not kid:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has no kid"
            )

        if alg != "RS256":
            raise HTTPException(
                status_code="401",
                detail="Unsupported signing algorithm"
            )

        key_data = next(
            (
                key
                for key in jwks["keys"]
                if key.get("kid") == kid
                and key.get("alg") == "RS256"
                and key.get("use") == "sig"
            ),
            None
        )

        if not key_data:
            raise HTTPException(
                status_code="401",
                detail="Signing key not found"
            )

        public_key = jwk.construct(key_data)

        payload = jwt.decode(
            token,
            public_key,
            algorithms=["RS256"],
            audience="account",
            issuer=ISSUER
        )

        return payload

    except JWTError:
        raise HTTPException(
            status_code="401",
            detail="Invalid token"
        )


security = HTTPBearer()  # Para leer el token del header Authorization: Bearer <token>

async def pre_security(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    payload = await decode_token(token)

    return payload


def require_role(role: str):

    def checker(
        payload: dict = Depends(pre_security)
    ):
        roles = payload.get("realm_access", {}).get("roles", [])

        if role not in roles:
            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions"
            )

        return payload

    return checker

@router.post("/create", dependencies=[Depends(pre_security)])
def create_character(character: CharacterCreate):
    char_id = str(uuid.uuid4())
    new_character = Character(
        id=char_id,
        hitpoints=character.hitpoints,
        num_lives=character.num_lives,
        damage_per_attack=character.damage_per_attack
    )

    collection.insert_one(new_character.to_dict())
    return {"id": char_id, "character": new_character.to_dict()}


@router.get("/",dependencies=[Depends(pre_security)])
def get_all_characters():
    characters = list(collection.find({}, {'_id': 0}))
    return characters


@router.get("/{char_id}",dependencies=[Depends(pre_security)])
def get_character(char_id: str):
    char_data = collection.find_one({"id": char_id}, {'_id': 0})
    if not char_data:
        raise HTTPException(status_code=404, detail="Character not found")
    return char_data


@router.put("/{char_id}/evolve",dependencies=[Depends(pre_security)])
def evolve_character(char_id: str):
    char_data = collection.find_one({"id": char_id})
    if not char_data:
        raise HTTPException(status_code=404, detail="Character not found")

    character = Character(**{k: v for k, v in char_data.items() if k != "_id"})
    character.evolve()

    collection.update_one({"id": char_id}, {"$set": character.to_dict()})
    return character.to_dict()


@router.delete("/{char_id}",dependencies=[Depends(pre_security)])
def delete_character(char_id: str):
    result = collection.delete_one({"id": char_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Character not found")
    return {"detail": "Character deleted"}