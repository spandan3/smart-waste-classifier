"""
Convert the fastai learner (training/export.pkl, produced by train.ipynb) into the
int8-quantised ONNX model the API serves, then measure it on the validation split.

    python training/export_onnx.py

Needs the training environment (training/requirements.txt). The export.pkl must be
loaded with the Python and fastai versions it was saved with (Python 3.10, fastai 2.8).
"""

from __future__ import annotations

import json
import pathlib
import warnings
from pathlib import Path

import numpy as np

pathlib.WindowsPath = pathlib.PosixPath  # the learner was exported on Windows
warnings.filterwarnings("ignore")

import onnxruntime as ort  # noqa: E402
import torch  # noqa: E402
from fastai.vision.all import RandomSplitter, get_image_files, load_learner  # noqa: E402
from onnxruntime.quantization import QuantType, quantize_dynamic  # noqa: E402
from PIL import Image, ImageOps  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
LEARNER = ROOT / "training" / "export.pkl"
FP32 = ROOT / "training" / "waste_fp32.onnx"
OUT = ROOT / "backend" / "model" / "waste_classifier.onnx"
METRICS = ROOT / "backend" / "model" / "metrics.json"
SIZE = 192
MEAN = np.array([0.485, 0.456, 0.406], np.float32)
STD = np.array([0.229, 0.224, 0.225], np.float32)


def preprocess(path: Path) -> np.ndarray:
    """Same steps as backend/app/classifier.py."""
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB").resize((SIZE, SIZE), Image.BILINEAR)
    return ((np.asarray(img, np.float32) / 255.0 - MEAN) / STD).transpose(2, 0, 1)


def main() -> None:
    learn = load_learner(LEARNER, cpu=True)
    vocab = list(learn.dls.vocab)
    torch.onnx.export(
        learn.model.eval(),
        torch.randn(1, 3, SIZE, SIZE),
        FP32,
        input_names=["image"],
        output_names=["logits"],
        dynamic_axes={"image": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=17,
        dynamo=False,
    )
    quantize_dynamic(str(FP32), str(OUT), weight_type=QuantType.QUInt8)

    # Validation split from train.ipynb: RandomSplitter(valid_pct=0.2, seed=42) over get_image_files order.
    files = get_image_files(ROOT / "data" / "train")
    _, valid_idx = RandomSplitter(valid_pct=0.2, seed=42)(files)
    valid = [files[i] for i in valid_idx]
    y = np.array([vocab.index(f.parent.name) for f in valid])
    session = ort.InferenceSession(str(OUT), providers=["CPUExecutionProvider"])
    preds = []
    for i in range(0, len(valid), 32):
        batch = np.stack([preprocess(f) for f in valid[i : i + 32]])
        preds.append(session.run(None, {"image": batch})[0].argmax(1))
    p = np.concatenate(preds)
    cm = np.zeros((len(vocab), len(vocab)), int)
    for t, q in zip(y, p, strict=True):
        cm[t, q] += 1
    accuracy = float((p == y).mean())
    print(f"int8 ONNX accuracy on {len(y)} validation images: {accuracy:.4f}")

    metrics = json.loads(METRICS.read_text()) if METRICS.exists() else {}
    metrics.update(
        {"classes": vocab, "n_valid": int(len(y)), "accuracy_int8_onnx": round(accuracy, 4), "confusion_matrix": cm.tolist()}
    )
    METRICS.write_text(json.dumps(metrics, indent=2) + "\n")


if __name__ == "__main__":
    main()
