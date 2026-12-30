from pydantic import BaseModel


class CategoryCreate(BaseModel):
    name: str


class Category(CategoryCreate):
    category_id: int