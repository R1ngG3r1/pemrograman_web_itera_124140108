from sqlalchemy import select

from .models.catalog import Author, Book


class EntryNotFound(Exception):
    pass


class InvalidAuthor(Exception):
    pass


class AuthorInUse(Exception):
    pass


class CatalogService:
    def __init__(self, session, model):
        self.session = session
        self.model = model

    def list_all(self):
        query = select(self.model).order_by(self.model.id)
        return self.session.scalars(query).all()

    def get(self, entry_id):
        entry = self.session.get(self.model, entry_id)
        if entry is None:
            raise EntryNotFound("Data tidak ditemukan.")
        return entry

    def create(self, data):
        self._check_author(data)
        entry = self.model(**data)
        self.session.add(entry)
        self.session.flush()
        return entry

    def update(self, entry_id, data):
        entry = self.get(entry_id)
        self._check_author(data)
        for field, value in data.items():
            setattr(entry, field, value)
        self.session.flush()
        return entry

    def delete(self, entry_id):
        entry = self.get(entry_id)

        if self.model is Author:
            query = select(Book.id).where(Book.author_id == entry_id).limit(1)
            if self.session.scalar(query) is not None:
                raise AuthorInUse("Penulis masih memiliki buku.")

        self.session.delete(entry)
        self.session.flush()

    def _check_author(self, data):
        if self.model is Book:
            author = self.session.get(Author, data["author_id"])
            if author is None:
                raise InvalidAuthor("Penulis dengan ID tersebut tidak ditemukan.")