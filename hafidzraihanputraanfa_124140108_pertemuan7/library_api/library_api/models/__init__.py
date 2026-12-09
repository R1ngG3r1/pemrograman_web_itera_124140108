from pathlib import Path

from dotenv import dotenv_values
from pyramid.settings import asbool
from sqlalchemy import engine_from_config
from sqlalchemy.engine import URL
from sqlalchemy.orm import configure_mappers, sessionmaker
import zope.sqlalchemy

# Import models before configuring their SQLAlchemy mappings.
from .catalog import Author, Book  # noqa: F401
from .mymodel import MyModel  # flake8: noqa

configure_mappers()


def get_engine(settings, prefix="sqlalchemy."):
    settings = settings.copy()

    if asbool(settings.get("db.use_dotenv", False)):
        env_path = Path(__file__).resolve().parents[2] / ".env"
        config = dotenv_values(env_path)

        settings[f"{prefix}url"] = URL.create(
            "postgresql+psycopg2",
            username=config["DB_USER"],
            password=config["DB_PASSWORD"],
            host=config["DB_HOST"],
            port=int(config["DB_PORT"]),
            database=config["DB_NAME"],
        )

    return engine_from_config(settings, prefix)


def get_session_factory(engine):
    factory = sessionmaker()
    factory.configure(bind=engine)
    return factory


def get_tm_session(session_factory, transaction_manager, request=None):
    """Create a session managed by the request's transaction manager."""
    dbsession = session_factory(info={"request": request})
    zope.sqlalchemy.register(
        dbsession,
        transaction_manager=transaction_manager,
    )
    return dbsession


def includeme(config):
    """Register database sessions for Pyramid requests."""
    settings = config.get_settings()
    settings["tm.manager_hook"] = "pyramid_tm.explicit_manager"

    config.include("pyramid_tm")
    config.include("pyramid_retry")

    # Tests can provide their own engine.
    dbengine = settings.get("dbengine")
    if not dbengine:
        dbengine = get_engine(settings)

    session_factory = get_session_factory(dbengine)
    config.registry["dbsession_factory"] = session_factory

    def dbsession(request):
        # Tests can provide their own session.
        dbsession = request.environ.get("app.dbsession")
        if dbsession is None:
            dbsession = get_tm_session(
                session_factory, request.tm, request=request
            )
        return dbsession

    config.add_request_method(dbsession, reify=True)