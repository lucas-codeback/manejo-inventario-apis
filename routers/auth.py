from fastapi import APIRouter, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from database import engine
from schemas import Token, UserCreate
from security import create_access_token, hash_password, verify_password

router = APIRouter(tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: UserCreate):
    password_hashed = hash_password(user.password)
    try:
        with engine.begin() as connection:
            result = connection.execute(
                text(
                    "INSERT INTO users (username, password_hash) "
                    "VALUES (:username, :password_hash)"
                ),
                {"username": user.username, "password_hash": password_hashed},
            )
            new_id = result.lastrowid
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ese nombre de usuario ya existe",
        )

    return {"user_id": new_id, "username": user.username, "role": "staff"}


@router.post("/login", response_model=Token)
def login(user: UserCreate):
    with engine.connect() as connection:
        row = connection.execute(
            text(
                "SELECT user_id, username, password_hash, role "
                "FROM users WHERE username = :username"
            ),
            {"username": user.username},
        ).mappings().first()

    if row is None or not verify_password(user.password, row["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
        )

    access_token = create_access_token(
        data={"sub": row["username"], "role": row["role"]}
    )
    return {"access_token": access_token, "token_type": "bearer"}

