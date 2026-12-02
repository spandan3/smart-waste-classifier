# Smart Waste Classifier: Frontend

React 19 + TypeScript + Vite + Tailwind CSS 4. See the [main README](../README.md).

```bash
npm install
cp .env.example .env   # optional: VITE_API_URL (default http://localhost:8000)
npm run dev            # http://localhost:5173
npm run lint
npm run build
```

- `src/components/Classifier.tsx`: upload, camera and sample images; recent results
- `src/components/ResultCard.tsx`: prediction, bin, tips and per-class probabilities
- `src/components/ModelInfo.tsx`: how it works, accuracy and confusion matrix
- `src/lib/image.ts`: in-browser downscaling before upload
