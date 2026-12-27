from asyncio import to_thread
from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm
from src.auth import create_token, check_token, PASSWORD
from src.brands import brands
from src.inference import decode_image, predict
from src.schemas import ServiceInfo, PredictionRequest, PredictionResponse, HistoryItem
from src.db import get_session, save_prediction, get_predictions, delete_prediction

router = APIRouter()

# переход в Swagger
@router.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/docs")

# информация о сервисе
@router.get("/info", response_model=ServiceInfo)
def get_info():
    return {
        "name": "BrandSight",
        "description": "Обнаружение логотипов спонсоров на изображениях",
        "model": "YOLO11m-OBB",
        "brands": list(brands)
    }

# авторизация
@router.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    if form.username != "admin" or form.password != PASSWORD:
        raise HTTPException(401, "Неверный логин или пароль")

    token = create_token(form.username)
    return {"access_token": token, "token_type": "bearer"}

# обработка изображения
@router.post("/forward", response_model=PredictionResponse)
async def forward(data: PredictionRequest, db=Depends(get_session)):
    try:
        image = decode_image(data.image_base64)
    except ValueError as error:
        raise HTTPException(422, str(error))

    result = await to_thread(predict, image, data.confidence)
    await save_prediction(db, result)
    return result

# история предсказаний
@router.get("/history", response_model=list[HistoryItem])
async def get_history(
    limit: int = Query(10, gt=0),
    offset: int = Query(0, ge=0),
    model_name: str | None = None,
    db=Depends(get_session),
    user=Depends(check_token)
):
    return await get_predictions(db, limit, offset, model_name)

# удаление записи из истории
@router.delete("/history/{id}")
async def delete_history(id: int, db=Depends(get_session), user=Depends(check_token)):
    deleted = await delete_prediction(db, id)

    if not deleted:
        raise HTTPException(404, "Запись не найдена")

    return {"deleted_id": id}