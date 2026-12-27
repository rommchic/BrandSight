import base64
from io import BytesIO
from pathlib import Path
from PIL import Image
from ultralytics import YOLO
from src.brands import brands

# загрузка модели
path = Path(__file__).resolve().parent.parent / "runs/Baseline/best.pt"
model = YOLO(str(path))

# названия брендов по id
names = {}
for brand, ids in brands.items():
    for id in ids:
        names[id] = brand

# преобразование base64 в изображение
def decode_image(image_base64):
    try:
        data = base64.b64decode(image_base64, validate=True)
        image = Image.open(BytesIO(data))
        if image.width * image.height > 16000000:
            raise ValueError

        return image.convert("RGB")
    except (ValueError, OSError, Image.DecompressionBombError):
        raise ValueError("Некорректное изображение")

# предсказание модели
def predict(image, confidence):
    result = model.predict(image, imgsz=1280, conf=confidence, iou=0.5,
                           device="cpu", verbose=False)[0]
    detections = []

    for box in result.obb or []:
        class_id = int(box.cls[0])
        brand = names.get(class_id, f"logo_{class_id}")
        score = float(box.conf[0])
        coords = box.xyxyxyxy[0].tolist()
        detections.append({
            "class_id": class_id,
            "brand": brand,
            "confidence": round(score, 4),
            "coordinates": coords
        })

    return {"detections_count": len(detections), "detections": detections}