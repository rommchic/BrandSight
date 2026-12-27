import base64
from io import BytesIO
from PIL import Image
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

# информация о сервисе
def test_info():
    r = client.get("/info")
    assert r.status_code == 200
    assert r.json()["name"] == "BrandSight"
    assert r.json()["model"] == "YOLO11m-OBB"

# обработка изображения
def test_forward(monkeypatch):
    async def fake_save(db, result):
        pass

    monkeypatch.setattr("src.routes.save_prediction", fake_save)

    image = Image.new("RGB", (640, 640), "white")
    buffer = BytesIO()
    image.save(buffer, "PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode()

    data = {"image_base64": encoded, "confidence": 0.99}
    r = client.post("/forward", json=data)

    assert r.status_code == 200
    assert r.json()["detections_count"] == 0
    assert r.json()["detections"] == []

# некорректные данные
def test_invalid_data():
    data = {"image_base64": "test", "confidence": 5}
    r = client.post("/forward", json=data)
    assert r.status_code == 422

# запрос истории без токена
def test_history_without_token():
    r = client.get("/history")
    assert r.status_code == 401