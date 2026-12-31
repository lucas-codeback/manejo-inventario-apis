from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal

#categorias
class CategoryCreate(BaseModel):
    name: str


class Category(CategoryCreate):
    category_id: int


#productos
class ProductCreate(BaseModel):
    name: str
    price: int = Field(gt=0)    #gt=mayor que
    min_stock: int = Field(default=0, ge=0)  #ge=mayor o igual que
    category_id: int


class Product(ProductCreate):
    product_id: int


#movimientos de stock
class MovementCreate(BaseModel):
    product_id: int
    type: Literal["IN", "OUT"]
    quantity: int = Field(gt=0)
    note: str | None = None


class Movement(MovementCreate):
    movement_id: int
    created_at: datetime