from fastapi import APIRouter, Depends, Request, status, Query, UploadFile, File
from dependency_injector.wiring import Provide, inject
from typing import Optional

from app.src.schemas.book_schemas import (
    BookCreate, BookUpdate, BookResponse, BookListResponse,
    BookSearchResponse, BookBulkUpload, BookBulkUploadResponse
)
from app.src.containers import Container
from app.src.services import BookService
from app.src.core.auth import auth

router = APIRouter(prefix="/api/v1/books", tags=["books"])


# def get_current_user(token: str = Depends(auth.decode_token)):
#     return token


@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
@inject
async def create_book(
    request: Request,
    book_data: BookCreate,
    book_service: BookService = Depends(Provide[Container.book_service]),
):
    return await book_service.create_book(book_data)


@router.get("/", response_model=BookListResponse)
@inject
async def get_books(
    request: Request,
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    title: Optional[str] = Query(None, description="Filter by title"),
    author: Optional[str] = Query(None, description="Filter by author"),
    genre: Optional[str] = Query(None, description="Filter by genre"),
    published_year_from: Optional[int] = Query(None, ge=1800, description="Filter by year from"),
    published_year_to: Optional[int] = Query(None, le=2024, description="Filter by year to"),
    sort_by: str = Query("title", description="Sort by field (title, year, author)"),
    sort_order: str = Query("asc", description="Sort order (asc, desc)"),
    book_service: BookService = Depends(Provide[Container.book_service])
):
    return await book_service.get_books(
        page=page,
        size=size,
        title=title,
        author=author,
        genre=genre,
        published_year_from=published_year_from,
        published_year_to=published_year_to,
        sort_by=sort_by,
        sort_order=sort_order
    )


@router.get("/search", response_model=BookSearchResponse)
@inject
async def search_books(
    query: str = Query(..., min_length=1, description="Search query"),
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    book_service: BookService = Depends(Provide[Container.book_service])
):
    return await book_service.search_books(query, page=page, size=size)


@router.get("/{book_id}", response_model=BookResponse)
@inject
async def get_book(
    book_id: int,
    book_service: BookService = Depends(Provide[Container.book_service])
):
    return await book_service.get_book(book_id)


@router.put("/{book_id}", response_model=BookResponse)
@inject
async def update_book(
    book_id: int,
    book_data: BookUpdate,
    book_service: BookService = Depends(Provide[Container.book_service]),
):
    return await book_service.update_book(book_id, book_data)


@router.delete("/{book_id}")
@inject
async def delete_book(
    book_id: int,
    book_service: BookService = Depends(Provide[Container.book_service]),
):
    return await book_service.delete_book(book_id)


@router.post("/bulk-upload", response_model=BookBulkUploadResponse)
@inject
async def bulk_upload_books(
    file: UploadFile = File(...),
    book_service: BookService = Depends(Provide[Container.book_service]),
):
    return await book_service.bulk_upload_from_file(file)
