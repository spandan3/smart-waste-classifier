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


# Refuse images whose pixel count could exhaust memory when decoded (a 13000x13000
# PNG compresses to under 1 MB). 40 MP covers any phone camera.
MAX_PIXELS = 40_000_000
Image.MAX_IMAGE_PIXELS = MAX_PIXELS


def _to_rgb(img: Image.Image) -> Image.Image:
    if img.mode in ("I;16", "I;16B", "I;16L", "I", "F"):
        # 16/32-bit images: scale to 8-bit instead of clipping everything to white.
        arr = np.asarray(img, dtype=np.float32)
        lo, hi = float(arr.min()), float(arr.max())
        arr = (arr - lo) / (hi - lo) * 255 if hi > lo else np.zeros_like(arr)
        img = Image.fromarray(arr.astype(np.uint8))
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        # Training photos have plain white backgrounds, so flatten transparency onto white.
        rgba = img.convert("RGBA")
        background = Image.new("RGB", rgba.size, (255, 255, 255))
        background.paste(rgba, mask=rgba.getchannel("A"))
        return background
    return img.convert("RGB")


def preprocess(data: bytes) -> np.ndarray:
    try:
        img = Image.open(io.BytesIO(data))  # lazy: only the header is read here
        if img.width * img.height > MAX_PIXELS:
            raise InvalidImage("That image is too large. Use a photo under 40 megapixels.")
        img.draft("RGB", (INPUT_SIZE * 4, INPUT_SIZE * 4))  # JPEG: decode at reduced size
        img = _to_rgb(ImageOps.exif_transpose(img))  # respect phone camera rotation
    except InvalidImage:
        raise
    except Image.DecompressionBombError as e:
        raise InvalidImage("That image is too large. Use a photo under 40 megapixels.") from e
    except (UnidentifiedImageError, OSError, ValueError) as e:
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
