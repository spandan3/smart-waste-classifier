import { useEffect, useRef, useState, type DragEvent } from "react"
import { Camera, ImageUp, Loader2, RotateCcw } from "lucide-react"
import { api, type ClassifyResult } from "../lib/api"
import { downscale } from "../lib/image"
import { CATEGORY_META, SAMPLES, pct } from "../lib/categories"
import { ResultCard } from "./ResultCard"

interface HistoryItem {
  id: number
  preview: string
  result: ClassifyResult
}

export function Classifier() {
  const fileInput = useRef<HTMLInputElement>(null)
  const cameraInput = useRef<HTMLInputElement>(null)
  const [preview, setPreview] = useState<string | null>(null)
  const [result, setResult] = useState<ClassifyResult | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [dragging, setDragging] = useState(false)
  const [history, setHistory] = useState<HistoryItem[]>([])
  const requestId = useRef(0)

  // Release object URLs from uploads when they're no longer shown.
  useEffect(() => {
    return () => {
      if (preview?.startsWith("blob:") && !history.some((h) => h.preview === preview)) URL.revokeObjectURL(preview)
    }
  }, [preview, history])

  const classify = async (image: Blob, name: string, previewUrl: string) => {
    const id = ++requestId.current
    setPreview(previewUrl)
    setResult(null)
    setError(null)
    setBusy(true)
    try {
      const res = await api.classify(image, name)
      if (id !== requestId.current) return // a newer image was chosen meanwhile
      setResult(res)
      setHistory((h) => [{ id, preview: previewUrl, result: res }, ...h].slice(0, 6))
    } catch (e) {
      if (id === requestId.current) setError((e as Error).message)
    } finally {
      if (id === requestId.current) setBusy(false)
    }
  }

  const onFile = async (file: File | undefined) => {
    if (!file) return
    if (!file.type.startsWith("image/")) {
      setError("Please choose an image file (JPEG, PNG or WebP).")
      return
    }
    const small = await downscale(file)
    classify(small, file.name, URL.createObjectURL(file))
  }

  const onSample = async (url: string, category: string) => {
    try {
      const blob = await (await fetch(url)).blob()
      classify(blob, `${category}.jpg`, url)
    } catch {
      setError("Couldn't load the sample image.")
    }
  }

  const onDrop = (e: DragEvent) => {
    e.preventDefault()
    setDragging(false)
    onFile(e.dataTransfer.files[0])
  }

  const reset = () => {
    requestId.current++
    setPreview(null)
    setResult(null)
    setError(null)
    setBusy(false)
  }

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <div className="space-y-4">
        <div
          onDragOver={(e) => {
            e.preventDefault()
            setDragging(true)
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={onDrop}
          className={`relative flex aspect-[4/3] items-center justify-center overflow-hidden rounded-2xl border-2 border-dashed bg-white transition-colors ${
            dragging ? "border-emerald-500 bg-emerald-50" : "border-slate-300"
          }`}
        >
          {preview ? (
            <>
              <img src={preview} alt="Selected item" className="h-full w-full object-contain" />
              {busy && (
                <div className="absolute inset-0 flex items-center justify-center bg-white/60 backdrop-blur-sm">
                  <Loader2 className="h-8 w-8 animate-spin text-emerald-600" />
                </div>
              )}
              <button
                onClick={reset}
                className="absolute top-3 right-3 inline-flex items-center gap-1 rounded-full bg-white/90 px-3 py-1.5 text-sm font-medium text-slate-700 shadow hover:bg-white"
              >
                <RotateCcw className="h-4 w-4" /> New photo
              </button>
            </>
          ) : (
            <div className="px-6 text-center">
              <ImageUp className="mx-auto h-12 w-12 text-slate-400" />
              <p className="mt-3 font-medium text-slate-900">Drop a photo of an item here</p>
              <p className="mt-1 text-sm text-slate-500">One item, on a plain background, works best.</p>
            </div>
          )}
        </div>

        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => fileInput.current?.click()}
            className="inline-flex flex-1 items-center justify-center gap-2 rounded-lg bg-emerald-600 px-4 py-2.5 font-medium text-white hover:bg-emerald-700"
          >
            <ImageUp className="h-4 w-4" /> Upload photo
          </button>
          <button
            onClick={() => cameraInput.current?.click()}
            className="inline-flex flex-1 items-center justify-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 font-medium text-slate-700 hover:bg-slate-50"
          >
            <Camera className="h-4 w-4" /> Take photo
          </button>
          <input
            ref={fileInput}
            type="file"
            accept="image/*"
            className="hidden"
            onChange={(e) => {
              onFile(e.target.files?.[0])
              e.target.value = ""
            }}
          />
          <input
            ref={cameraInput}
            type="file"
            accept="image/*"
            capture="environment"
            className="hidden"
            onChange={(e) => {
              onFile(e.target.files?.[0])
              e.target.value = ""
            }}
          />
        </div>

        <div>
          <p className="mb-2 text-sm font-medium text-slate-600">No photo handy? Try a sample:</p>
          <div className="grid grid-cols-6 gap-2">
            {SAMPLES.map((s) => (
              <button
                key={s.category}
                onClick={() => onSample(s.url, s.category)}
                className="group overflow-hidden rounded-lg border border-slate-200 bg-white hover:border-emerald-400"
                title={`Sample: ${s.category}`}
              >
                <img src={s.url} alt={`Sample ${s.category}`} className="aspect-square w-full object-cover group-hover:opacity-90" />
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="space-y-4">
        {error && <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">{error}</div>}
        {result ? (
          <ResultCard result={result} />
        ) : (
          !error && (
            <div className="flex h-full min-h-64 items-center justify-center rounded-2xl border border-slate-200 bg-white p-8 text-center text-slate-500">
              {busy ? "Analysing…" : "The result and disposal tips will appear here."}
            </div>
          )
        )}

        {history.length > 1 && (
          <div>
            <p className="mb-2 text-sm font-medium text-slate-600">Recent</p>
            <div className="flex gap-2 overflow-x-auto pb-1">
              {history.map((h) => {
                const Icon = CATEGORY_META[h.result.category]?.icon
                return (
                  <button
                    key={h.id}
                    onClick={() => {
                      requestId.current++
                      setBusy(false)
                      setError(null)
                      setPreview(h.preview)
                      setResult(h.result)
                    }}
                    className="relative h-16 w-16 shrink-0 overflow-hidden rounded-lg border border-slate-200"
                    title={`${h.result.guidance.label} · ${pct(h.result.confidence)}`}
                  >
                    <img src={h.preview} alt="" className="h-full w-full object-cover" />
                    {Icon && (
                      <span className="absolute right-0.5 bottom-0.5 rounded bg-white/90 p-0.5">
                        <Icon className="h-3.5 w-3.5" style={{ color: CATEGORY_META[h.result.category].color }} />
                      </span>
                    )}
                  </button>
                )
              })}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
