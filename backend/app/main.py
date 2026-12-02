import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, HTTPException, Request, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from . import classifier
from .guidance import GUIDANCE

MAX_UPLOAD_BYTES = 10 * 1024 * 1024


class Guidance(BaseModel):
    label: str
    bin: str
    bin_label: str
    tips: list[str]
    fact: str


class Score(BaseModel):
    category: str
    label: str
    confidence: float


class ClassifyOut(BaseModel):
    category: str
    confidence: float
    uncertain: bool
    scores: list[Score]
    guidance: Guidance


@asynccontextmanager
async def lifespan(_: FastAPI):
    classifier._session()  # load the model once at startup
    yield


app = FastAPI(
    title="Smart Waste Classifier API",
    description="Classifies a photo of waste into cardboard, glass, metal, paper, plastic or trash.",
    version="2.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",") if o.strip()],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/model")
def model_info():
    """Model description and validation metrics (accuracy, confusion matrix)."""
    return classifier.metrics()


@app.get("/api/categories", response_model=dict[str, Guidance])
def categories():
    return GUIDANCE


@app.middleware("http")
async def limit_body_size(request: Request, call_next):
    """Reject oversized uploads before the body is received and spooled to disk."""
    length = request.headers.get("content-length")
    if length and length.isdigit() and int(length) > MAX_UPLOAD_BYTES + 64 * 1024:
        return JSONResponse({"detail": "Images must be under 10 MB."}, status_code=413)
    return await call_next(request)


@app.post("/api/classify", response_model=ClassifyOut)
def classify(file: UploadFile = File(...)):
    # A plain (sync) endpoint: FastAPI runs it in a worker thread, so decoding and
    # inference don't block other requests. The ONNX session is thread-safe.
    data = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, "Images must be under 10 MB.")
    if not data:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "The file is empty.")
    try:
        ranked = classifier.predict(data)
    except classifier.InvalidImage as e:
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, str(e)) from None

    top, confidence = ranked[0]
    return ClassifyOut(
        category=top,
        confidence=round(confidence, 4),
        uncertain=confidence < classifier.LOW_CONFIDENCE,
        scores=[Score(category=c, label=GUIDANCE[c]["label"], confidence=round(p, 4)) for c, p in ranked],
        guidance=Guidance(**GUIDANCE[top]),
    )
