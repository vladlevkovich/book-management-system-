from pydantic import BaseModel, Field, ConfigDict, validator
from typing import List, Optional
from datetime import datetime
from enum import Enum


class GenreEnum(str, Enum):
    FICTION = "Fiction"
    NON_FICTION = "Non-Fiction"
    SCIENCE = "Science"
    TECHNOLOGY = "Technology"
    HISTORY = "History"
    BIOGRAPHY = "Biography"
    MYSTERY = "Mystery"
    ROMANCE = "Romance"
    FANTASY = "Fantasy"
    SCIENCE_FICTION = "Science Fiction"
    HORROR = "Horror"
    POETRY = "Poetry"
    DRAMA = "Drama"
    COMEDY = "Comedy"
    TRAVEL = "Travel"
    COOKING = "Cooking"
    HEALTH = "Health"
    BUSINESS = "Business"
    EDUCATION = "Education"
    ART = "Art"


class AuthorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)


class AuthorCreate(AuthorBase):
    pass


class AuthorUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)


class AuthorResponse(AuthorBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created: datetime
    updated: datetime


class GenreBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)


class GenreCreate(GenreBase):
    pass


class GenreUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)


class GenreResponse(GenreBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created: datetime
    updated: datetime


class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    published_year: int = Field(..., ge=1800, le=2024)
    author_names: Optional[List[str]] = Field(..., min_items=1)
    genres: List[GenreEnum] = Field(..., min_items=1)

    @validator('published_year')
    def validate_published_year(cls, v):
        current_year = datetime.now().year
        if v < 1800 or v > current_year:
            raise ValueError(f'Published year must be between 1800 and {current_year}')
        return v


class BookCreate(BookBase):
    pass


class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    published_year: Optional[int] = Field(None, ge=1800, le=2024)
    author_names: Optional[List[str]] = Field(None, min_items=1)
    genres: Optional[List[GenreEnum]] = Field(None, min_items=1)

    @validator('published_year')
    def validate_published_year(cls, v):
        if v:
            current_year = datetime.now().year
            if v < 1800 or v > current_year:
                raise ValueError(f'Published year must be between 1800 and {current_year}')
        return v


class BookResponse(BaseModel):  # Не наслідуємо від BookBase
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str] = None
    published_year: int
    authors: List[AuthorResponse]  # Змінено з author на authors
    genres: List[GenreResponse]    # Залишається як є
    created: datetime
    updated: datetime


class BookListResponse(BaseModel):
    books: List[BookResponse]
    total: int
    page: int
    size: int
    pages: int


class BookSearchResponse(BaseModel):
    books: List[BookResponse]
    total: int
    query: str


class BookBulkUpload(BaseModel):
    books: List[BookCreate] = Field(..., min_items=1, max_items=100)


class BookBulkUploadResponse(BaseModel):
    success_count: int
    error_count: int
    errors: List[str] = []
    created_books: List[BookResponse] = []
