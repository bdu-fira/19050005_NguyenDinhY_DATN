# PAD_core.py

import numpy as np
import cv2
import onnxruntime as ort

class LivenessDetector:
    def __init__(self, model_path="cdcn_pp.onnx"):
        self.session = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name

    def preprocess(self, frame):
        img = cv2.resize(frame, (256, 256))
        img = img.astype(np.float32) / 255.0
        img = np.transpose(img, (2, 0, 1))       # (H, W, C) → (C, H, W)
        img = np.expand_dims(img, axis=0)        # (1, 3, 256, 256)
        return img

    def postprocess(self, output):
        depth_map = output[0]
        if depth_map.ndim == 4:
            depth_map = depth_map[0, 0]
        elif depth_map.ndim == 3:
            depth_map = depth_map[0]
        score = float(np.mean(depth_map))
        return score

    def predict(self, frame):
        input_tensor = self.preprocess(frame)
        outputs = self.session.run(None, {self.input_name: input_tensor})
        score = self.postprocess(outputs)
        return score
