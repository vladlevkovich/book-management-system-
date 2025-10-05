from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import func, String, Integer, Text, DateTime, ForeignKey, Table, Column
from sqlalchemy.dialects.postgresql import ARRAY
from datetime import datetime
from typing import List, Optional
from .base import Base

book_authors = Table(
    'book_authors',
    Base.metadata,
    Column('book_id', Integer, ForeignKey('books.id', ondelete='CASCADE'), primary_key=True),
    Column('author_id', Integer, ForeignKey('authors.id', ondelete='CASCADE'), primary_key=True)
)

book_genres = Table(
    'book_genres',
    Base.metadata,
    Column('book_id', Integer, ForeignKey('books.id', ondelete='CASCADE'), primary_key=True),
    Column('genre_id', Integer, ForeignKey('genres.id', ondelete='CASCADE'), primary_key=True)
)


class Book(Base):
    __tablename__ = 'books'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    published_year: Mapped[int] = mapped_column(Integer, nullable=False, index=True)

    created: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    authors: Mapped[List["Author"]] = relationship(
        "Author",
        secondary=book_authors,
        back_populates="books",
        lazy="selectin",
    )

    genres: Mapped[List["Genre"]] = relationship(
        "Genre",
        secondary=book_genres,
        back_populates="books",
        lazy="selectin",
    )

    def __repr__(self):
        return f"<Book(id={self.id}, title='{self.title}', published_year={self.published_year})>"


class Author(Base):
    __tablename__ = 'authors'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    created: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    books: Mapped[List["Book"]] = relationship(
        "Book",
        secondary=book_authors,
        back_populates="authors",
        lazy="selectin",
    )


class Genre(Base):
    __tablename__ = 'genres'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    books: Mapped[List["Book"]] = relationship(
        "Book",
        secondary=book_genres,
        back_populates="genres",
        lazy="selectin",
    )
