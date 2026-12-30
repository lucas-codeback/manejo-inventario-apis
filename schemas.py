from pydantic import BaseModel, Field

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

