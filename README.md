# ♻️ Smart Waste Classifier

Take a photo of an item and find out which bin it belongs in. A fine-tuned
**ConvNeXt-Tiny** classifies it as cardboard, glass, metal, paper, plastic or
trash, and the app shows disposal tips for that category.

![Classifying a photo](docs/screenshots/result.png)

## Highlights

- **98.9% accuracy** on 1,010 held-out photos (TrashNet), with the confusion
  matrix shown in the app.
- **Lightweight serving:** the model is exported to ONNX and int8-quantised
  (115 MB → 29 MB). The API needs only FastAPI, ONNX Runtime and Pillow, with
  no PyTorch, and classifies an image in about 70 ms on a CPU.
- **Built for phones:** take a photo directly. Images are downscaled in the
  browser before upload, and EXIF rotation is respected.
- **Honest output:** the app shows probabilities for every class and flags
  low-confidence predictions with the runner-up.

<img src="docs/screenshots/model.png" alt="Validation accuracy and confusion matrix" />

## Run it locally

Requirements: Python 3.11+, Node 20.19+, and [Git LFS](https://git-lfs.com)
(the model file is stored with LFS).

```bash
git clone https://github.com/spandan3/smart-waste-classifier.git
cd smart-waste-classifier
git lfs pull

cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload    # http://localhost:8000 (API docs at /docs)
```

```bash
# second terminal
cd frontend
npm install
npm run dev                      # http://localhost:5173
```

No photo handy? The page has six sample images to try.

## Model

| | |
|---|---|
| Architecture | ConvNeXt-Tiny (ImageNet-pretrained), fine-tuned 5 epochs with fastai |
| Data | [TrashNet](https://huggingface.co/datasets/garythung/trashnet): 5,054 photos, 6 classes |
| Input | 192×192, squish-resized, ImageNet normalisation |
| Validation | 20% random hold-out (seed 42), 1,010 images |
| Accuracy | **99.1%** original fastai model · **98.9%** int8 ONNX model (served) |
| Size / speed | 29 MB · about 70 ms per image on a laptop-class CPU |

The 11 errors are spread across look-alike pairs: glass vs metal, cardboard/trash vs paper, plastic vs glass.

**Limitations.** TrashNet photos show one item on a plain white background, so
accuracy on cluttered, real-world scenes will be lower than the validation
number. Classes like "trash" are broad, and local recycling rules vary, so the
app's guidance is general.

## API

| Endpoint | Description |
|----------|-------------|
| `POST /api/classify` | Multipart `file` (JPEG/PNG/WebP, ≤ 10 MB). Returns category, confidence, `uncertain`, all class scores and disposal guidance |
| `GET /api/model` | Model description, accuracy and confusion matrix |
| `GET /api/categories` | Disposal guidance for every class |
| `GET /api/health` | Health check |

```bash
curl -F file=@frontend/public/samples/glass.jpg http://localhost:8000/api/classify
```

## Training and export

The dataset isn't committed. To reproduce the model:

```bash
cd training
pip install -r requirements.txt     # Python 3.10 environment with fastai + PyTorch (CPU)
python download_dataset.py          # TrashNet -> data/train/<class>/
jupyter notebook train.ipynb        # fine-tune, writes training/export.pkl
python export_onnx.py               # -> backend/model/waste_classifier.onnx + metrics.json
```

`export_onnx.py` also re-scores the quantised model on the validation split,
using the same preprocessing as the API.

## Development

```bash
# backend (from backend/, with requirements-dev.txt installed)
pytest && ruff check .
```

```bash
# frontend (from frontend/)
npm run lint && npm run build
```

CI runs both on pushes to `main` and on pull requests.

```
backend/
  app/          FastAPI app, ONNX inference, disposal guidance
  model/        waste_classifier.onnx (Git LFS) and metrics.json
  tests/        API tests using held-out sample photos
frontend/       React + TypeScript + Tailwind CSS (Vite)
training/       notebook, dataset download, ONNX export
```

## Deploying

- **Backend:** any Python host (Render, Railway, Fly...). `backend/Procfile`
  runs uvicorn. Make sure the host fetches Git LFS files, and set `CORS_ORIGINS`
  to your frontend URL. The model needs about 200 MB of RAM.
- **Frontend:** Vercel or Netlify with `VITE_API_URL` set to the backend URL.

## Tech stack

**ML:** fastai, PyTorch, timm (training) · ONNX Runtime (serving) ·
**Backend:** FastAPI, Pillow, NumPy · **Frontend:** React 19, TypeScript, Vite,
Tailwind CSS 4
