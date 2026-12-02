"""
Convert the fastai learner (training/export.pkl, produced by train.ipynb) into the
float16 ONNX model the API serves, then measure it on the validation split.

float16 halves the file size with no change in accuracy; dynamic int8 quantisation
was tried and cost ~0.8 points while being slower on CPU.

    python training/export_onnx.py

Needs the training environment (training/requirements.txt). The export.pkl must be
loaded with the Python and fastai versions it was saved with (Python 3.10, fastai 2.8).
"""

from __future__ import annotations

import json
import pathlib
import sys
import warnings
from pathlib import Path

import numpy as np

pathlib.WindowsPath = pathlib.PosixPath  # the learner was exported on Windows
warnings.filterwarnings("ignore")

import onnx  # noqa: E402
import onnxruntime as ort  # noqa: E402
import torch  # noqa: E402
from fastai.vision.all import RandomSplitter, get_image_files, load_learner  # noqa: E402
from onnxconverter_common import float16  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
LEARNER = ROOT / "training" / "export.pkl"
FP32 = ROOT / "training" / "waste_fp32.onnx"
OUT = ROOT / "backend" / "model" / "waste_classifier.onnx"
METRICS = ROOT / "backend" / "model" / "metrics.json"
SIZE = 192

sys.path.insert(0, str(ROOT / "backend"))
from app.classifier import preprocess  # noqa: E402  (score with exactly the API's preprocessing)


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
    onnx.save(float16.convert_float_to_float16(onnx.load(FP32), keep_io_types=True), OUT)

    # Validation split from train.ipynb: RandomSplitter(valid_pct=0.2, seed=42) over the
    # *sorted* file list (directory listing order differs between operating systems).
    files = sorted(get_image_files(ROOT / "data" / "train"))
    _, valid_idx = RandomSplitter(valid_pct=0.2, seed=42)(files)
    valid = [files[i] for i in valid_idx]
    y = np.array([vocab.index(f.parent.name) for f in valid])
    session = ort.InferenceSession(str(OUT), providers=["CPUExecutionProvider"])
    # One image at a time, exactly as the API runs it.
    p = np.array([session.run(None, {"image": preprocess(f.read_bytes())})[0][0].argmax() for f in valid])
    cm = np.zeros((len(vocab), len(vocab)), int)
    for t, q in zip(y, p, strict=True):
        cm[t, q] += 1
    accuracy = float((p == y).mean())
    print(f"ONNX accuracy on {len(y)} validation images: {accuracy:.4f}")

    metrics = json.loads(METRICS.read_text()) if METRICS.exists() else {}
    metrics.update(
        {"classes": vocab, "n_valid": int(len(y)), "accuracy": round(accuracy, 4), "confusion_matrix": cm.tolist()}
    )
    METRICS.write_text(json.dumps(metrics, indent=2) + "\n")


if __name__ == "__main__":
    main()
