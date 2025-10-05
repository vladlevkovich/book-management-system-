import json
from typing import List, Optional
from fastapi import HTTPException, status, UploadFile, File

from app.src.repository.book_repository import BookRepository
from app.src.schemas.book_schemas import (
    BookCreate, BookUpdate, BookResponse, BookListResponse,
    BookSearchResponse, BookBulkUploadResponse, BookBulkUpload
)


class BookService:
    def __init__(self, book_repository: BookRepository):
        self.book_repository = book_repository

    async def create_book(self, book_data: BookCreate) -> BookResponse:
        try:
            book_dict = book_data.model_dump()
            book = await self.book_repository.create(book_dict)
            return BookResponse.model_validate(book)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Error creating book: {str(e)}"
            )

    async def get_book(self, book_id: int) -> BookResponse:
        book = await self.book_repository.get_by_id(book_id)
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book not found"
            )
        return BookResponse.model_validate(book)

    async def get_books(
            self,
            page: int = 1,
            size: int = 10,
            title: Optional[str] = None,
            author: Optional[str] = None,
            genre: Optional[str] = None,
            published_year_from: Optional[int] = None,
            published_year_to: Optional[int] = None,
            sort_by: str = "title",
            sort_order: str = "asc"
    ) -> BookListResponse:
        skip = (page - 1) * size

        books, total = await self.book_repository.get_all(
            skip=skip,
            limit=size,
            title=title,
            author=author,
            genre=genre,
            published_year_from=published_year_from,
            published_year_to=published_year_to,
            sort_by=sort_by,
            sort_order=sort_order
        )

        book_responses = [BookResponse.model_validate(book) for book in books]
        pages = (total + size - 1) // size

        return BookListResponse(
            books=book_responses,
            total=total,
            page=page,
            size=size,
            pages=pages
        )

    async def search_books(self, query: str, page: int = 1, size: int = 10) -> BookSearchResponse:
        skip = (page - 1) * size

        books, total = await self.book_repository.search(query, skip=skip, limit=size)

        book_responses = [BookResponse.model_validate(book) for book in books]

        return BookSearchResponse(
            books=book_responses,
            total=total,
            query=query
        )

    async def update_book(self, book_id: int, book_data: BookUpdate) -> BookResponse:
        if not any([book_data.title, book_data.description, book_data.published_year,
                    book_data.author_names, book_data.genres]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No data provided for update"
            )

        book = await self.book_repository.update(book_id, book_data)
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book not found"
            )

        return BookResponse.model_validate(book)

    async def delete_book(self, book_id: int) -> dict:
        success = await self.book_repository.delete(book_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book not found"
            )
        return {"message": "Book deleted"}

    async def bulk_upload_books(self, books_data: List[BookCreate]) -> BookBulkUploadResponse:
        books_dict = [book.model_dump() for book in books_data]
        created_books, errors = await self.book_repository.bulk_create(books_dict)

        created_responses = [BookResponse.model_validate(book) for book in created_books]

        return BookBulkUploadResponse(
            success_count=len(created_books),
            error_count=len(errors),
            errors=errors,
            created_books=created_responses
        )

    async def bulk_upload_from_file(self, file: UploadFile = File(...)) -> BookBulkUploadResponse:
        content = await file.read()
        try:
            data = json.loads(content.decode('utf-8'))
            upload_data = BookBulkUpload(**data)
            return await self.bulk_upload_books(upload_data.books)
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid JSON"
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid data structure: {str(e)}"
            )
