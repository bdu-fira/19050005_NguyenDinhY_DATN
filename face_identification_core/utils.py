import os
import cv2
import numpy as np
import faiss
import pickle


def initialize_empty_faiss_index(output_folder="face_index", vector_dim=512):
    """Khởi tạo FAISS index và file label nếu chưa tồn tại"""
    os.makedirs(output_folder, exist_ok=True)
    index_path = os.path.join(output_folder, "face.index")
    label_path = os.path.join(output_folder, "face_ids.pkl")

    if not os.path.exists(index_path) or not os.path.exists(label_path):
        index = faiss.IndexFlatIP(vector_dim)
        faiss.write_index(index, index_path)
        with open(label_path, "wb") as f:
            pickle.dump([], f)


def extract_face_embedding(image_bgr, face_app):
    """
    Nhận diện khuôn mặt lớn nhất trong ảnh và trích xuất embedding
    """
    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    faces = face_app.get(image_rgb)
    if not faces:
        return None
    largest_face = max(faces, key=lambda f: f.bbox[2] * f.bbox[3])
    return largest_face.embedding


def update_faiss_index_with_vector(embedding, label, index_folder="face_index"):
    """
    Thêm embedding + label vào FAISS index và lưu lại
    """
    index_path = os.path.join(index_folder, "face.index")
    label_path = os.path.join(index_folder, "face_ids.pkl")

    if not os.path.exists(index_path) or not os.path.exists(label_path):
        initialize_empty_faiss_index(index_folder)

    # Load index và labels
    index = faiss.read_index(index_path)
    with open(label_path, "rb") as f:
        labels = pickle.load(f)

    # Normalize và thêm vào index
    embedding = np.array([embedding]).astype("float32")
    faiss.normalize_L2(embedding)
    index.add(embedding)
    labels.append(label)

    # Lưu lại
    faiss.write_index(index, index_path)
    with open(label_path, "wb") as f:
        pickle.dump(labels, f)


def load_index_and_labels(index_folder="face_index"):
    """
    Load FAISS index và danh sách labels
    """
    index_path = os.path.join(index_folder, "face.index")
    label_path = os.path.join(index_folder, "face_ids.pkl")

    if not os.path.exists(index_path) or not os.path.exists(label_path):
        return None, []

    index = faiss.read_index(index_path)
    with open(label_path, "rb") as f:
        labels = pickle.load(f)
    return index, labels


def identify_face_from_embedding(embedding, index, labels, threshold=0.3):
    """
    Trả về label tương ứng nếu embedding đủ giống với vector trong FAISS
    """
    if index is None or not labels:
        return "Unknown", 0.0

    embedding = np.array([embedding]).astype("float32")
    faiss.normalize_L2(embedding)
    scores, indices = index.search(embedding, 1)

    score = float(scores[0][0])
    idx = int(indices[0][0])

    if score >= threshold and idx < len(labels):
        return labels[idx], score
    return "Unknown", score


def detect_faces_and_draw(frame, app, index, labels, threshold=0.3):
    """
    Vẽ bounding box + label nhận diện lên frame
    """
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    faces = app.get(frame_rgb)

    for face in faces:
        x1, y1, x2, y2 = map(int, face.bbox)
        embedding = np.array([face.embedding]).astype("float32")
        faiss.normalize_L2(embedding)
        scores, indices = index.search(embedding, 1)

        label = "Unknown"
        if scores[0][0] >= threshold and indices[0][0] < len(labels):
            label = labels[indices[0][0]]

        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, f"{label} ({scores[0][0]:.2f})", (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    return frame
