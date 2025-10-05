from fastapi import FastAPI, Depends

from app.src.routers import user_routers, book_routers
from app.src.containers import Container
from app.src.middleware import get_current_user


class CreateApp:
    def __init__(self):
        self.container = Container()
        self.container.container_config.db.url.from_env("DB_URL")
        self.app = FastAPI()
        self.db = self.container.db

        self.app.include_router(user_routers)
        self.app.include_router(book_routers, dependencies=[Depends(get_current_user)])


application = CreateApp()
app = application.app
db = application.db
