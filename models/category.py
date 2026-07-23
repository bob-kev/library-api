from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List, TYPE_CHECKING

if TYPE_CHECKING:
    from models.book import Book


# Shared properties across models
class CategoryBase(SQLModel):
    name: str = Field(min_length=2, max_length=50)


# Model for creating a Category (incoming request payload)
class CategoryCreate(CategoryBase):
    pass


# Database table model
class Category(CategoryBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(unique=True, index=True, min_length=2, max_length=50)

    # Relationship to books
    books: List["Book"] = Relationship(back_populates="category")