import pytest
from sqlalchemy import create_engine, event
from webtest import TestApp

from library_api import main
from library_api.models.meta import Base


AUTHORS = "/api/v1/authors"
BOOKS = "/api/v1/books"


@pytest.fixture
def api_client():
    engine = create_engine("sqlite://")

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _record):
        connection.execute("PRAGMA foreign_keys=ON")

    try:
        Base.metadata.create_all(engine)
        yield TestApp(main({}, dbengine=engine))
    finally:
        engine.dispose()


def test_author_crud(api_client):
    response = api_client.post_json(
        AUTHORS, {"name": "Penulis Uji"}, status=201
    )
    author = response.json
    url = f"{AUTHORS}/{author['id']}"

    assert api_client.get(AUTHORS, status=200).json == [author]
    assert api_client.get(url, status=200).json == author

    updated = api_client.put_json(
        url, {"name": "Penulis Revisi"}, status=200
    )
    assert updated.json["name"] == "Penulis Revisi"

    api_client.delete(url, status=204)
    api_client.get(url, status=404)


def test_book_crud_and_author_relation(api_client):
    author = api_client.post_json(
        AUTHORS, {"name": "Penulis Uji"}, status=201
    ).json
    payload = {
        "title": "Buku Uji",
        "publication_year": 2024,
        "author_id": author["id"],
    }
    book = api_client.post_json(BOOKS, payload, status=201).json
    book_url = f"{BOOKS}/{book['id']}"
    author_url = f"{AUTHORS}/{author['id']}"

    assert api_client.get(BOOKS, status=200).json == [book]
    assert api_client.get(book_url, status=200).json == book

    updated = api_client.put_json(
        book_url, {**payload, "title": "Buku Revisi"}, status=200
    )
    assert updated.json["title"] == "Buku Revisi"

    api_client.delete(author_url, status=409)
    api_client.delete(book_url, status=204)
    api_client.get(book_url, status=404)
    api_client.delete(author_url, status=204)


def test_book_rejects_unknown_author(api_client):
    response = api_client.post_json(
        BOOKS,
        {"title": "Buku Uji", "publication_year": 2024, "author_id": 999},
        status=422,
    )
    assert response.json["error"] == "Penulis dengan ID tersebut tidak ditemukan."  