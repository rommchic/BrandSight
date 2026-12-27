import os
from dotenv import load_dotenv
from sqlalchemy import select, JSON
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

load_dotenv()

engine = create_async_engine(os.getenv("DATABASE_URL"))
Session = async_sessionmaker(engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

# таблица предсказаний
class Prediction(Base):
    __tablename__ = "predictions"
    id: Mapped[int] = mapped_column(primary_key=True)
    model_name: Mapped[str]
    result: Mapped[dict] = mapped_column(JSON)

# подключение к БД
async def get_session():
    async with Session() as db:
        yield db

# сохранение результата
async def save_prediction(db, result):
    row = Prediction(model_name="YOLO11m-OBB", result=result)
    db.add(row)
    await db.commit()

# получение истории
async def get_predictions(db, limit, offset, model_name):
    query = select(Prediction)
    if model_name is not None:
        query = query.where(Prediction.model_name == model_name)
    query = query.order_by(Prediction.id)
    query = query.limit(limit).offset(offset)
    rows = await db.scalars(query)

    history = []
    for row in rows:
        item = row.result.copy()
        item["id"] = row.id
        item["model_name"] = row.model_name
        history.append(item)

    return history

# удаление записи
async def delete_prediction(db, prediction_id):
    row = await db.get(Prediction, prediction_id)
    if row is None:
        return False
    await db.delete(row)
    await db.commit()
    return True