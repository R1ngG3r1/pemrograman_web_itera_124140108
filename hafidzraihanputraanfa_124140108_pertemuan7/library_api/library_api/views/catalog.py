from marshmallow import ValidationError
from pyramid.response import Response
from pyramid.view import exception_view_config, view_config
from sqlalchemy.exc import IntegrityError

from ..models.catalog import Author, Book
from ..schemas import AuthorSchema, BookSchema
from ..services import AuthorInUse, CatalogService, EntryNotFound, InvalidAuthor


class InvalidJSON(Exception):
    pass


RESOURCES = {
    "authors": (Author, AuthorSchema(), "author_detail"),
    "author_detail": (Author, AuthorSchema(), "author_detail"),
    "books": (Book, BookSchema(), "book_detail"),
    "book_detail": (Book, BookSchema(), "book_detail"),
}


def get_resource(request):
    model, schema, detail_route = RESOURCES[request.matched_route.name]
    return CatalogService(request.dbsession, model), schema, detail_route


def get_entry_id(request):
    try:
        entry_id = int(request.matchdict["id"])
    except ValueError as exc:
        raise EntryNotFound("ID tidak valid.") from exc

    if not 1 <= entry_id <= 2147483647:
        raise EntryNotFound("ID tidak valid.")
    return entry_id


def load_payload(request, schema):
    try:
        payload = request.json_body
    except ValueError as exc:
        raise InvalidJSON("Body harus berupa JSON yang valid.") from exc

    return schema.load(payload)


@view_config(route_name="authors", request_method="GET", renderer="json")
@view_config(route_name="books", request_method="GET", renderer="json")
def list_entries(request):
    service, schema, _ = get_resource(request)
    return schema.dump(service.list_all(), many=True)


@view_config(route_name="author_detail", request_method="GET", renderer="json")
@view_config(route_name="book_detail", request_method="GET", renderer="json")
def get_entry(request):
    service, schema, _ = get_resource(request)
    return schema.dump(service.get(get_entry_id(request)))


@view_config(route_name="authors", request_method="POST", renderer="json")
@view_config(route_name="books", request_method="POST", renderer="json")
def create_entry(request):
    service, schema, detail_route = get_resource(request)
    entry = service.create(load_payload(request, schema))
    request.response.status_int = 201
    request.response.location = request.route_url(detail_route, id=entry.id)
    return schema.dump(entry)


@view_config(route_name="author_detail", request_method="PUT", renderer="json")
@view_config(route_name="book_detail", request_method="PUT", renderer="json")
def update_entry(request):
    service, schema, _ = get_resource(request)
    entry = service.update(get_entry_id(request), load_payload(request, schema))
    return schema.dump(entry)


@view_config(route_name="author_detail", request_method="DELETE")
@view_config(route_name="book_detail", request_method="DELETE")
def delete_entry(request):
    service, _, _ = get_resource(request)
    service.delete(get_entry_id(request))
    return Response(status=204)


@exception_view_config(context=InvalidJSON, renderer="json")
@exception_view_config(context=EntryNotFound, renderer="json")
@exception_view_config(context=InvalidAuthor, renderer="json")
@exception_view_config(context=AuthorInUse, renderer="json")
def catalog_error(error, request):
    statuses = {
        InvalidJSON: 400,
        EntryNotFound: 404,
        InvalidAuthor: 422,
        AuthorInUse: 409,
    }
    request.response.status_int = statuses[type(error)]
    return {"error": str(error)}


@exception_view_config(context=ValidationError, renderer="json")
def validation_error(error, request):
    request.response.status_int = 422
    return {"error": "Data tidak valid.", "details": error.messages}


@exception_view_config(context=IntegrityError, renderer="json")
def integrity_error(error, request):
    request.tm.doom()
    request.response.status_int = 409
    return {"error": "Perubahan ditolak oleh aturan database."}