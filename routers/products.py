from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from database import engine
from schemas import Product, ProductCreate

from security import get_current_user


router = APIRouter(tags=["products"])


@router.get("/products", response_model=list[Product])
def get_products():
    with engine.connect() as connection:
        rows = connection.execute(
            text("SELECT product_id, name, price, min_stock, category_id FROM products ORDER BY product_id")
        )
        return [dict(row._mapping) for row in rows]


@router.post("/products", response_model=Product, status_code=status.HTTP_201_CREATED)
def post_product(product: ProductCreate, current_user: dict = Depends(get_current_user)):
    
    data = product.model_dump() #para simplificar el codigo, omitiendo lo redundante de escribir lo mismo 2 veces
    
    try:
        with engine.begin() as connection:
            result = connection.execute(
                text(
                    "INSERT INTO products (name, price, min_stock, category_id) "
                    "VALUES (:name, :price, :min_stock, :category_id)"
                ),
                data,
            )
            last_id = result.lastrowid
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se pudo crear el producto (verifica que category_id exista)",
        )

    return {"product_id":last_id, **data}


@router.put("/products/{product_id}", response_model=Product)
def mod_product(product_id: int, product: ProductCreate, current_user: dict = Depends(get_current_user)):
    
    data = {"product_id":product_id, **product.model_dump()}
    
    try:
        with engine.begin() as connection:
            result = connection.execute(
                text(
                    "UPDATE products "
                    "SET name = :name, price = :price, min_stock = :min_stock, category_id = :category_id "
                    "WHERE product_id = :product_id"
                ),
                data,
            )
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se pudo actualizar el producto (verifica que category_id exista)",
        )

    if result.rowcount == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El producto no existe",
        )

    return data


@router.delete("/products/{product_id}")
def del_product(product_id: int, current_user: dict = Depends(get_current_user)):
    try:
        with engine.begin() as connection:
            result = connection.execute(
                text("DELETE FROM products WHERE product_id = :product_id"),
                {"product_id": product_id},
            )
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede eliminar el producto porque tiene movimientos asociados",
        )

    if result.rowcount == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El producto no existe",
        )

    return {"mensaje":"Producto eliminado correctamente"}
