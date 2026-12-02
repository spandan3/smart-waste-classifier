import io
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.mark.parametrize("category", ["cardboard", "glass", "metal", "paper", "plastic", "trash"])
def test_classifies_held_out_examples(client, category):
    with open(FIXTURES / f"{category}.jpg", "rb") as f:
        r = client.post("/api/classify", files={"file": (f"{category}.jpg", f, "image/jpeg")})
    assert r.status_code == 200
    body = r.json()
    assert body["category"] == category
    assert body["guidance"]["label"].lower() == category
    assert abs(sum(s["confidence"] for s in body["scores"]) - 1) < 1e-3
    assert [s["confidence"] for s in body["scores"]] == sorted((s["confidence"] for s in body["scores"]), reverse=True)


def test_png_and_rotated_images_work(client):
    img = Image.open(FIXTURES / "glass.jpg").rotate(90, expand=True)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    r = client.post("/api/classify", files={"file": ("x.png", buf.getvalue(), "image/png")})
    assert r.status_code == 200


def test_rejects_non_images_and_empty_files(client):
    assert client.post("/api/classify", files={"file": ("a.txt", b"hello", "text/plain")}).status_code == 415
    assert client.post("/api/classify", files={"file": ("a.jpg", b"", "image/jpeg")}).status_code == 400


def test_rejects_large_uploads(client):
    big = b"\xff" * (10 * 1024 * 1024 + 1)
    assert client.post("/api/classify", files={"file": ("a.jpg", big, "image/jpeg")}).status_code == 413


def test_model_and_category_endpoints(client):
    info = client.get("/api/model").json()
    assert info["classes"] == ["cardboard", "glass", "metal", "paper", "plastic", "trash"]
    assert len(info["confusion_matrix"]) == 6
    cats = client.get("/api/categories").json()
    assert set(cats) == set(info["classes"])
    assert cats["trash"]["bin"] == "landfill"
