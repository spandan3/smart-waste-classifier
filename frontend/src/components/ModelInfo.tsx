import { useEffect, useState } from "react"
import { api, type ModelInfo as Info } from "../lib/api"
import { pct } from "../lib/categories"

export function ModelInfo() {
  const [info, setInfo] = useState<Info | null>(null)

  useEffect(() => {
    api.model().then(setInfo).catch(() => setInfo(null))
  }, [])

  const steps = [
    ["Photo", "Resized to 192×192 and normalised, exactly as in training."],
    ["ConvNeXt-Tiny", "ImageNet-pretrained CNN, fine-tuned on TrashNet with fastai."],
    ["ONNX Runtime", "Exported and int8-quantised: 29 MB, about 70 ms per image on a CPU."],
    ["Guidance", "The predicted class maps to a bin, tips and a fact."],
  ]

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <div className="rounded-2xl border border-slate-200 bg-white p-6">
        <h3 className="font-semibold text-slate-900">How it works</h3>
        <ol className="mt-4 space-y-4">
          {steps.map(([title, body], i) => (
            <li key={title} className="flex gap-3">
              <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-emerald-100 text-sm font-semibold text-emerald-700">
                {i + 1}
              </span>
              <div>
                <p className="font-medium text-slate-900">{title}</p>
                <p className="text-sm text-slate-600">{body}</p>
              </div>
            </li>
          ))}
        </ol>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-6">
        <div className="flex items-baseline justify-between gap-4">
          <h3 className="font-semibold text-slate-900">Validation results</h3>
          {info && (
            <span className="text-3xl font-semibold text-emerald-600">{pct(info.accuracy_int8_onnx)}</span>
          )}
        </div>
        {info ? (
          <>
            <p className="mt-1 text-sm text-slate-600">
              Accuracy on {info.n_valid.toLocaleString()} held-out TrashNet photos the model never trained on. Confusion
              matrix (rows: true class, columns: predicted):
            </p>
            <ConfusionMatrix classes={info.classes} matrix={info.confusion_matrix} />
          </>
        ) : (
          <p className="mt-2 text-sm text-slate-500">Start the backend to load the model's validation metrics.</p>
        )}
      </div>
    </div>
  )
}

function ConfusionMatrix({ classes, matrix }: { classes: string[]; matrix: number[][] }) {
  const max = Math.max(...matrix.flat())
  return (
    <div className="mt-4 overflow-x-auto">
      <table className="w-full text-center text-xs">
        <thead>
          <tr>
            <th />
            {classes.map((c) => (
              <th key={c} className="px-1 pb-1 font-medium text-slate-500 capitalize">
                <span className="hidden sm:inline">{c}</span>
                <span className="sm:hidden">{c.slice(0, 5)}</span>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {matrix.map((row, i) => (
            <tr key={classes[i]}>
              <th className="pr-2 text-right font-medium text-slate-500 capitalize">{classes[i]}</th>
              {row.map((v, j) => {
                const diag = i === j
                const alpha = v === 0 ? 0 : 0.15 + 0.85 * (v / max)
                return (
                  <td
                    key={j}
                    className="h-9 min-w-9 border border-white font-medium"
                    style={{
                      background: diag ? `rgba(5,150,105,${alpha})` : v ? "rgba(220,38,38,0.18)" : "#f8fafc",
                      color: diag && alpha > 0.5 ? "white" : v ? "#0f172a" : "#cbd5e1",
                    }}
                  >
                    {v}
                  </td>
                )
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
