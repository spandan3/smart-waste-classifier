"""ONNX Runtime inference for the waste classifier (no PyTorch needed at runtime)."""

from __future__ import annotations

import io
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps, UnidentifiedImageError

MODEL_DIR = Path(__file__).resolve().parents[1] / "model"
MODEL_PATH = MODEL_DIR / "waste_classifier.onnx"
METRICS_PATH = MODEL_DIR / "metrics.json"

# Must match training: fastai Resize(192, method="squish") + ImageNet normalisation.
INPUT_SIZE = 192
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

# Below this the UI says the model is unsure and shows the runner-up.
LOW_CONFIDENCE = 0.6


class InvalidImage(ValueError):
    pass


@lru_cache(maxsize=1)
def metrics() -> dict:
    return json.loads(METRICS_PATH.read_text())


def classes() -> list[str]:
    return metrics()["classes"]


@lru_cache(maxsize=1)
def _session() -> ort.InferenceSession:
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    return ort.InferenceSession(str(MODEL_PATH), sess_options=opts, providers=["CPUExecutionProvider"])


def preprocess(data: bytes) -> np.ndarray:
    try:
        img = Image.open(io.BytesIO(data))
        img = ImageOps.exif_transpose(img).convert("RGB")  # respect phone camera rotation
    except (UnidentifiedImageError, OSError) as e:
        raise InvalidImage("Couldn't read that image. Use a JPEG, PNG or WebP file.") from e
    img = img.resize((INPUT_SIZE, INPUT_SIZE), Image.BILINEAR)
    x = (np.asarray(img, dtype=np.float32) / 255.0 - MEAN) / STD
    return x.transpose(2, 0, 1)[None]


def _softmax(z: np.ndarray) -> np.ndarray:
    e = np.exp(z - z.max())
    return e / e.sum()


def predict(data: bytes) -> list[tuple[str, float]]:
    """Return (class, probability) pairs, most likely first."""
    logits = _session().run(None, {"image": preprocess(data)})[0][0]
    probs = _softmax(logits.astype(np.float64))
    order = np.argsort(-probs)
    names = classes()
    return [(names[i], float(probs[i])) for i in order]
