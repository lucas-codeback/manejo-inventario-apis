from fastapi import APIRouter, status, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from database import engine
from schemas import Category, CategoryCreate

router = APIRouter(tags=["categories"])


@router.get("/categories", response_model=list[Category])
def get_categories():
    with engine.connect() as connection:
        rows = connection.execute(
            text("SELECT category_id, name FROM categories ORDER BY category_id")
        )
        return [dict(row._mapping) for row in rows]


@router.post("/categories", response_model=Category, status_code=status.HTTP_201_CREATED)
def create_category(category: CategoryCreate):
    try:
        with engine.begin() as connection:
            result = connection.execute(
                text("INSERT INTO categories (name) VALUES (:name)"),
                {"name": category.name},
            )
            new_id = result.lastrowid
    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Ya existe una categoría con ese nombre",
        )

    return {"category_id": new_id, "name": category.name}


