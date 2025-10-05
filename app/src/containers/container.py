from dependency_injector import containers, providers
from app.src.core import Database, config
from app.src.services import UserService, BookService
from app.src.repository import UserRepository, BookRepository


class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(
        modules=[
            'app.src.routers.user_routers',
            'app.src.routers.book_routers',
        ]
    )

    container_config = providers.Configuration()

    db = providers.Singleton(Database, db_url=config.DB_URL)
    session = providers.Resource(lambda db: db.db_session(), db=db)

    user_repository = providers.Factory(UserRepository, session=session)
    book_repository = providers.Factory(BookRepository, session=session)

    user_service = providers.Factory(UserService, user_repository=user_repository)
    book_service = providers.Factory(BookService, book_repository=book_repository)
