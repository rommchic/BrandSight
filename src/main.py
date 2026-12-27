from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.db import Base, engine
from src.routes import router

# создание таблиц при запуске
@asynccontextmanager
async def lifespan(app):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()

app = FastAPI(
    title="BrandSight",
    description="Обнаружение логотипов спонсоров в спортивных трансляциях",
    version="0.4.0",
    lifespan=lifespan
)

app.include_router(router)