from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy import  text
from sqlalchemy.exc import IntegrityError
from database import engine
from schemas import Movement, MovementCreate

from security import get_current_user


router = APIRouter(tags=["movements"])

@router.get("/movements", response_model=list[Movement])
def get_move():
    with engine.connect() as connection:
        rows = connection.execute(
            text("SELECT * FROM movements")
        )
        return [dict(row._mapping) for row in rows]


@router.post("/movements", status_code=status.HTTP_201_CREATED)
def post_move(movement: MovementCreate, current_user: dict = Depends(get_current_user)):
    try:
        with engine.begin() as connection:
            result = connection.execute(
                text("INSERT INTO movements (product_id, type, quantity, note)"
                    "VALUES (:product_id, :type, :quantity, :note)"),
                {"product_id":movement.product_id, "type":movement.type, "quantity":movement.quantity, "note":movement.note}                
            )
            last_id = result.lastrowid
            
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El producto indicado no existe"
        )
    return {"movement_id":last_id ,"product_id":movement.product_id, "type":movement.type, "quantity":movement.quantity, "note":movement.note}


#obtener el stock de algun producto en especifico mediante el id
@router.get("/products/stock/{product_id}")
def get_product_stock(product_id: int):
    with engine.connect() as connection:
        row = connection.execute(
            text(
                "SELECT p.product_id, p.name, p.min_stock, "
                "COALESCE(SUM(CASE "
                    "WHEN m.type = 'IN' THEN m.quantity "
                    "WHEN m.type = 'OUT' THEN -m.quantity "
                    "ELSE 0 END), 0) AS current_stock "
                "FROM products p "
                "LEFT JOIN movements m ON p.product_id = m.product_id "
                "WHERE p.product_id = :product_id "
                "GROUP BY p.product_id, p.name, p.min_stock"
            ),
            {"product_id": product_id},
        ).mappings().first()

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El producto no existe",
        )

    current_stock = int(row["current_stock"])
    return {
        "product_id": row["product_id"],
        "name": row["name"],
        "current_stock": current_stock,
        "min_stock": row["min_stock"],
        "low_stock": current_stock < row["min_stock"],
    }