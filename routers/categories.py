from fastapi import APIRouter, status, HTTPException, Depends
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from database import engine
from schemas import Category, CategoryCreate

from security import get_current_user #para validar cada PUT, POST DELETE de los archivos, asi solo modifican los que tengan permisos


router = APIRouter(tags=["categories"])


@router.get("/categories", response_model=list[Category])
def get_categories():
    with engine.connect() as connection:
        rows = connection.execute(
            text("SELECT category_id, name FROM categories ORDER BY category_id")
        )
        return [dict(row._mapping) for row in rows]


@router.post("/categories", response_model=Category, status_code=status.HTTP_201_CREATED)
def create_category(category: CategoryCreate, current_user: dict = Depends(get_current_user)):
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

@router.put("/categories/{category_id}", response_model=Category)
def mod_category(category_id: int, category: CategoryCreate, current_user: dict = Depends(get_current_user)):
    try:
        with engine.begin() as connection:
            result = connection.execute(
                text("UPDATE categories SET name = :name WHERE category_id = :category_id"),
                {"name": category.name, "category_id": category_id},
            )
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe una categoría con ese nombre",
        )

    if result.rowcount == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La categoría no existe",
        )

    return {"category_id": category_id, "name": category.name}


@router.delete("/categories/{category_id}")
def del_category(category_id: int, current_user: dict = Depends(get_current_user)):
    try:
        with engine.begin() as connection:
            result = connection.execute(
                text("DELETE FROM categories WHERE category_id = :category_id"),
                {"category_id": category_id},
            )
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede eliminar la categoria porque tiene productos asociados",
        )

    if result.rowcount == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontro el id de la categoria",
        )

    return {"mensaje": "Categoria eliminada correctamente"}
