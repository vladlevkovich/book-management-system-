from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import List, Optional, Tuple

from app.src.models import Book, Author, Genre, book_authors, book_genres
from app.src.schemas import BookCreate, BookUpdate


class BookRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, book_data: BookCreate) -> Book:
        book = Book(
            title=book_data["title"],
            description=book_data.description,
            published_year=book_data.published_year,
        )

        self.session.add(book)
        await self.session.flush()

        if book_data.author_names:
            await self._add_authors_to_book(book, book_data.author_names)

        if book_data.genres:
            await self._add_genres_to_book(book, book_data.genres)

        await self.session.commit()
        await self.session.refresh(book)
        return book

    async def get_by_id(self, book_id: int) -> Optional[Book]:
        result = await self.session.execute(
            select(Book)
            .options(selectinload(Book.authors), selectinload(Book.genres))
            .where(Book.id == book_id)
        )
        return result.scalar_one_or_none()

    async def get_all(
            self,
            skip: int = 0,
            limit: int = 10,
            title: Optional[str] = None,
            author: Optional[str] = None,
            genre: Optional[str] = None,
            published_year_from: Optional[int] = None,
            published_year_to: Optional[int] = None,
            sort_by: str = "title",
            sort_order: str = "asc"
    ):

        query = select(Book).options(selectinload(Book.authors), selectinload(Book.genres))

        if title:
            query = query.where(Book.title.ilike(f"%{title}%"))

        if author:
            query = query.join(book_authors).join(Author).where(
                Author.name.ilike(f"%{author}%")
            )

        if genre:
            query = query.join(book_genres).join(Genre).where(
                Genre.name.ilike(f"%{genre}%")
            )

        if published_year_from:
            query = query.where(Book.published_year >= published_year_from)

        if published_year_to:
            query = query.where(Book.published_year <= published_year_to)

        if sort_by == "title":
            order_column = Book.title
        elif sort_by == "year":
            order_column = Book.published_year
        elif sort_by == "author":
            query = query.join(book_authors).join(Author)
            order_column = Author.name
        else:
            order_column = Book.title

        if sort_order.lower() == "desc":
            query = query.order_by(order_column.desc())
        else:
            query = query.order_by(order_column.asc())

        count_query = select(func.count(Book.id))
        if title:
            count_query = count_query.where(Book.title.ilike(f"%{title}%"))
        if author:
            count_query = count_query.join(book_authors).join(Author).where(
                Author.name.ilike(f"%{author}%")
            )
        if genre:
            count_query = count_query.join(book_genres).join(Genre).where(
                Genre.name.ilike(f"%{genre}%")
            )
        if published_year_from:
            count_query = count_query.where(Book.published_year >= published_year_from)
        if published_year_to:
            count_query = count_query.where(Book.published_year <= published_year_to)

        total_result = await self.session.execute(count_query)
        total = total_result.scalar()

        query = query.offset(skip).limit(limit)

        result = await self.session.execute(query)
        books = result.scalars().all()

        return books, total

    async def search(self, query: str, skip: int = 0, limit: int = 10):
        search_query = select(Book).options(selectinload(Book.authors), selectinload(Book.genres))

        search_query = search_query.join(book_authors).join(Author).where(
            or_(
                Book.title.ilike(f"%{query}%"),
                Author.name.ilike(f"%{query}%")
            )
        )

        count_query = select(func.count(Book.id)).join(book_authors).join(Author).where(
            or_(
                Book.title.ilike(f"%{query}%"),
                Author.name.ilike(f"%{query}%")
            )
        )

        total_result = await self.session.execute(count_query)
        total = total_result.scalar()

        search_query = search_query.offset(skip).limit(limit)

        result = await self.session.execute(search_query)
        books = result.scalars().all()

        return books, total

    async def update(self, book_id: int, book_data: BookUpdate) -> Optional[Book]:
        book = await self.get_by_id(book_id)
        if not book:
            return None

        if book_data.title is not None:
            book.title = book_data.title
        if book_data.description is not None:
            book.description = book_data.description
        if book_data.published_year is not None:
            book.published_year = book_data.published_year

        if book_data.author_names:
            await self.session.execute(
                book_authors.delete().where(book_authors.c.book_id == book_id)
            )
            await self._add_authors_to_book(book, book_data.author_names)

        if book_data.genres:
            await self.session.execute(
                book_genres.delete().where(book_genres.c.book_id == book_id)
            )
            await self._add_genres_to_book(book, book_data.genres)

        await self.session.commit()
        await self.session.refresh(book)
        return book

    async def delete(self, book_id: int) -> bool:
        book = await self.get_by_id(book_id)
        if not book:
            return False

        await self.session.delete(book)
        await self.session.commit()
        return True

    async def bulk_create(self, books_data: List[dict]) -> Tuple[List[Book], List[str]]:
        created_books = []
        errors = []

        for i, book_data in enumerate(books_data):
            try:
                book = await self.create(book_data)
                created_books.append(book)
            except Exception as e:
                errors.append(f"Book {i + 1}: {str(e)}")

        return created_books, errors

    async def _add_authors_to_book(self, book: Book, author_names: List[str]):
        for author_name in author_names:
            author = await self._get_or_create_author(author_name)
            await self.session.execute(
                book_authors.insert().values(book_id=book.id, author_id=author.id)
            )

    async def _add_genres_to_book(self, book: Book, genres: List[str]):
        for genre_name in genres:
            genre = await self._get_or_create_genre(genre_name)
            await self.session.execute(
                book_genres.insert().values(book_id=book.id, genre_id=genre.id)
            )

    async def _get_or_create_author(self, name: str) -> Author:
        result = await self.session.execute(
            select(Author).where(Author.name == name)
        )
        author = result.scalar_one_or_none()

        if not author:
            author = Author(name=name)
            self.session.add(author)
            await self.session.flush()

        return author

    async def _get_or_create_genre(self, name: str) -> Genre:
        result = await self.session.execute(
            select(Genre).where(Genre.name == name)
        )
        genre = result.scalar_one_or_none()

        if not genre:
            genre = Genre(name=name)
            self.session.add(genre)
            await self.session.flush()

        return genre
