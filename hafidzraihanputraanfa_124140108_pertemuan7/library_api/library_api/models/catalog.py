from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from .meta import Base


class Author(Base):
    __tablename__ = "authors"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)

    books = relationship("Book", back_populates="author", passive_deletes="all")


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    publication_year = Column(Integer, nullable=False)
    author_id = Column(
        Integer,
        ForeignKey("authors.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    author = relationship("Author", back_populates="books")