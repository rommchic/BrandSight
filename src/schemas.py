from pydantic import BaseModel, Field

# информация о сервисе
class ServiceInfo(BaseModel):
    name: str
    description: str
    model: str
    brands: list[str]

# входные данные
class PredictionRequest(BaseModel):
    image_base64: str = Field(min_length=1, max_length=12000000)
    confidence: float = Field(0.25, ge=0, le=1)

# найденный логотип
class Detection(BaseModel):
    class_id: int
    brand: str
    confidence: float
    coordinates: list[list[float]]

# результат предсказания
class PredictionResponse(BaseModel):
    detections_count: int
    detections: list[Detection]

# запись в истории
class HistoryItem(PredictionResponse):
    id: int
    model_name: str