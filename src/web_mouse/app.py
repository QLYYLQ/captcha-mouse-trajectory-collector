from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from web_mouse.config import settings
from web_mouse.database import init_db
from web_mouse.routes.api import router as api_router
from web_mouse.routes.pages import router as pages_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db(settings.db_path)
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="web_mouse", lifespan=lifespan)
    app.mount("/static", StaticFiles(directory=str(settings.static_dir)), name="static")
    app.include_router(api_router)
    app.include_router(pages_router)
    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("web_mouse.app:app", host=settings.host, port=settings.port, reload=True)
