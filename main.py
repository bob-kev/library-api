from typing import List, Optional
from fastapi import FastAPI, HTTPException, Depends, status
from sqlmodel import Session, select, SQLModel

from database.session import get_session, engine
from models.book import Book, BookCreate, BookUpdate
from models.category import Category, CategoryCreate

# Initialize database tables
SQLModel.metadata.create_all(engine)

app = FastAPI(
    title="Library API",
    description="A simple library management API",
    version="1.0.0"
)


@app.get("/")
def root():
    return {"message": "Welcome to the Library API"}


# ==========================================
# BOOK ENDPOINTS
# ==========================================

@app.post("/books", response_model=Book, status_code=status.HTTP_201_CREATED)
def create_book(book: BookCreate, session: Session = Depends(get_session)):
    """Create a new book"""
    db_book = Book.model_validate(book)
    session.add(db_book)
    session.commit()
    session.refresh(db_book)
    return db_book


@app.get("/books", response_model=List[Book])
def list_books(
    skip: int = 0,
    limit: int = 10,
    available: Optional[bool] = None,
    session: Session = Depends(get_session)
):
    """List all books"""
    query = select(Book)

    if available is not None:
        query = query.where(Book.available == available)

    return session.exec(query.offset(skip).limit(limit)).all()


@app.get("/books/{book_id}", response_model=Book)
def get_book(book_id: int, session: Session = Depends(get_session)):
    """Get a specific book by ID"""
    book = session.get(Book, book_id)

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


# ==========================================
# CATEGORY ENDPOINTS
# ==========================================

@app.post("/categories", response_model=Category, status_code=status.HTTP_201_CREATED)
def create_category(
    category: CategoryCreate, 
    session: Session = Depends(get_session)
):
    """Create a new category"""
    # Check if a category with the same name already exists
    existing = session.exec(
        select(Category).where(Category.name == category.name)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Category already exists"
        )

    db_category = Category.model_validate(category)
    session.add(db_category)
    session.commit()
    session.refresh(db_category)

    return db_category


@app.get("/categories", response_model=List[Category])
def list_categories(
    skip: int = 0, 
    limit: int = 100, 
    session: Session = Depends(get_session)
):
    """List all categories"""
    categories = session.exec(select(Category).offset(skip).limit(limit)).all()
    return categories