import { AlertTriangle, Lightbulb, Recycle, Trash2 } from "lucide-react"
import type { ClassifyResult } from "../lib/api"
import { CATEGORY_META, pct } from "../lib/categories"

export function ResultCard({ result }: { result: ClassifyResult }) {
  const meta = CATEGORY_META[result.category]
  const Icon = meta.icon
  const g = result.guidance
  const recyclable = g.bin === "recycling"
  const runnerUp = result.scores[1]

  return (
    <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
      <div className="flex items-center gap-4 border-b border-slate-100 p-5">
        <span className="rounded-xl p-3" style={{ background: `${meta.color}18`, color: meta.color }}>
          <Icon className="h-7 w-7" />
        </span>
        <div className="flex-1">
          <p className="text-sm text-slate-500">This looks like</p>
          <p className="text-2xl font-semibold text-slate-900">{g.label}</p>
        </div>
        <div className="text-right">
          <p className="text-2xl font-semibold text-slate-900">{pct(result.confidence)}</p>
          <p className="text-xs text-slate-500">confidence</p>
        </div>
      </div>

      <div className="space-y-5 p-5">
        {result.uncertain && runnerUp && (
          <p className="flex items-start gap-2 rounded-lg bg-amber-50 px-3 py-2 text-sm text-amber-800">
            <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
            Not sure. It could also be {runnerUp.label.toLowerCase()} ({pct(runnerUp.confidence)}). Try a clearer photo of
            just the item.
          </p>
        )}

        <div
          className={`flex items-center gap-3 rounded-xl px-4 py-3 font-medium ${
            recyclable ? "bg-emerald-50 text-emerald-800" : "bg-slate-100 text-slate-800"
          }`}
        >
          {recyclable ? <Recycle className="h-5 w-5" /> : <Trash2 className="h-5 w-5" />}
          {g.bin_label}
        </div>

        <div>
          <h3 className="mb-2 text-sm font-semibold text-slate-900">Before you toss it</h3>
          <ul className="space-y-1.5 text-sm text-slate-600">
            {g.tips.map((t) => (
              <li key={t} className="flex gap-2">
                <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-emerald-500" />
                {t}
              </li>
            ))}
          </ul>
          <p className="mt-2 text-xs text-slate-400">Rules vary by city. Check your local recycling guide.</p>
        </div>

        <p className="flex gap-2 rounded-lg bg-slate-50 px-3 py-2 text-sm text-slate-600">
          <Lightbulb className="mt-0.5 h-4 w-4 shrink-0 text-amber-500" /> {g.fact}
        </p>

        <div>
          <h3 className="mb-2 text-sm font-semibold text-slate-900">All classes</h3>
          <div className="space-y-1.5">
            {result.scores.map((s) => (
              <div key={s.category} className="flex items-center gap-3 text-sm">
                <span className="w-20 text-slate-600">{s.label}</span>
                <div className="h-2 flex-1 overflow-hidden rounded-full bg-slate-100">
                  <div
                    className="h-full rounded-full transition-all duration-500"
                    style={{ width: `${s.confidence * 100}%`, background: CATEGORY_META[s.category]?.color }}
                  />
                </div>
                <span className="w-12 text-right text-slate-500">{pct(s.confidence)}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
