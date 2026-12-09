def includeme(config):
    config.add_static_view('static', 'static', cache_max_age=3600)
    config.add_route('home', '/')
    config.add_route("authors", "/api/v1/authors")
    config.add_route("author_detail", "/api/v1/authors/{id}")
    config.add_route("books", "/api/v1/books")
    config.add_route("book_detail", "/api/v1/books/{id}")