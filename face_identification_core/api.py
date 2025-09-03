from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
import cv2
import numpy as np
from insightface.app import FaceAnalysis
from utils import (
    initialize_empty_faiss_index,
    extract_face_embedding,
    update_faiss_index_with_vector,
    load_index_and_labels,
    identify_face_from_embedding,
)
from datetime import datetime
import redis
from PAD_core import LivenessDetector  # ← Thêm vào
from fastapi import Body


app = FastAPI()

# Khởi tạo model
face_app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
face_app.prepare(ctx_id=0)
initialize_empty_faiss_index()
pad_detector = LivenessDetector("cdcn_pp.onnx")  # ← Thêm vào

# Cấu hình Redis
HOST = 'localhost'
PORT = 6379
STREAM_KEY = 'attendance_events'

# Kết nối Redis
r = redis.Redis(host=HOST, port=PORT, decode_responses=True)


def read_image_from_upload(file: UploadFile):
    contents = file.file.read()
    np_arr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    return image


@app.post("/face-register/")
async def register_face(
    name: str = Form(...),
    file: UploadFile = File(...)
):
    image = read_image_from_upload(file)

    # Check liveness trước khi cho đăng ký
    liveness_score = pad_detector.predict(image)
    if liveness_score < 0.4:
        raise HTTPException(status_code=403, detail="Liveness check failed. Spoof attempt detected.")

    embedding = extract_face_embedding(image, face_app)
    if embedding is None:
        raise HTTPException(status_code=400, detail="No face detected.")

    update_faiss_index_with_vector(embedding, name)
    return JSONResponse({
        "message": f"Registered face for '{name}' successfully.",
        "liveness_score": round(liveness_score, 3)
    })


@app.post("/recognize/")
async def recognize_face(
    file: UploadFile = File(...)
):
    image = read_image_from_upload(file)

    # Kiểm tra ảnh giả trước khi nhận diện
    liveness_score = pad_detector.predict(image)
    if liveness_score < 0.6:
        return JSONResponse({
            "label": None,
            "confidence": 0.0,
            "liveness_score": round(liveness_score, 3),
            "is_live": 0,
            "message": "Liveness check failed. Possibly a spoofed face."
        })

    embedding = extract_face_embedding(image, face_app)
    if embedding is None:
        raise HTTPException(status_code=400, detail="No face detected.")

    index, labels = load_index_and_labels()
    label, score = identify_face_from_embedding(embedding, index, labels)

    event = {
        "student_code": label,
        "timestamp": datetime.now().timestamp(),
        "confidence": round(score, 4),
        "liveness_score": round(liveness_score, 3),
        "is_live": 1
    }

    r.xadd(STREAM_KEY, event)

    return JSONResponse(event)

@app.post("/simulate_event/")
async def simulate_event(
    student_code: str = Body(..., embed=True),
    confidence: float = Body(1.0, embed=True),
    liveness_score: float = Body(1.0, embed=True),
    is_live: int = Body(1, embed=True)
):
    """
    Giả lập đẩy dữ liệu attendance vào Redis stream (bỏ qua face/liveness detection).
    """
    event = {
        "student_code": student_code,
        "timestamp": datetime.now().timestamp(),
        "confidence": round(confidence, 4),
        "liveness_score": round(liveness_score, 3),
        "is_live": is_live
    }

    r.xadd(STREAM_KEY, event)

    return JSONResponse({
        "status": "ok",
        "message": "Simulated event pushed to Redis stream.",
        "event": event
    })


@app.get("/")
def root():
    return {"message": "Face Recognition + Liveness Detection API is running."}












