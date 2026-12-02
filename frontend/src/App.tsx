import { Leaf } from "lucide-react"
import { Classifier } from "./components/Classifier"
import { ModelInfo } from "./components/ModelInfo"

export default function App() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-emerald-50/60 to-slate-50">
      <header className="border-b border-slate-200/70 bg-white/80 backdrop-blur">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
          <div className="flex items-center gap-2">
            <span className="rounded-lg bg-emerald-600 p-1.5 text-white">
              <Leaf className="h-5 w-5" />
            </span>
            <span className="text-lg font-semibold text-slate-900">Smart Waste Classifier</span>
          </div>
          <a href="#how" className="text-sm font-medium text-slate-600 hover:text-slate-900">
            How it works
          </a>
        </div>
      </header>

      <main className="mx-auto max-w-6xl space-y-14 px-4 py-10 sm:px-6">
        <section>
          <div className="mb-8 max-w-2xl">
            <h1 className="text-3xl font-semibold tracking-tight text-slate-900 sm:text-4xl">
              Not sure which bin it goes in?
            </h1>
            <p className="mt-3 text-lg text-slate-600">
              Snap or upload a photo. A computer-vision model identifies cardboard, glass, metal, paper, plastic or trash
              and tells you how to dispose of it.
            </p>
          </div>
          <Classifier />
        </section>

        <section id="how" className="scroll-mt-20">
          <h2 className="mb-4 text-xl font-semibold text-slate-900">The model</h2>
          <ModelInfo />
        </section>
      </main>

      <footer className="border-t border-slate-200 py-6 text-center text-xs text-slate-400">
        Trained on the TrashNet dataset · ConvNeXt-Tiny · FastAPI + ONNX Runtime · React
      </footer>
    </div>
  )
}
