import { Box, FileText, GlassWater, Milk, Trash2, Wrench, type LucideIcon } from "lucide-react"

export const CATEGORY_META: Record<string, { icon: LucideIcon; color: string; soft: string }> = {
  cardboard: { icon: Box, color: "#b45309", soft: "bg-amber-50 text-amber-800 ring-amber-600/20" },
  glass: { icon: GlassWater, color: "#0891b2", soft: "bg-cyan-50 text-cyan-800 ring-cyan-600/20" },
  metal: { icon: Wrench, color: "#64748b", soft: "bg-slate-100 text-slate-800 ring-slate-600/20" },
  paper: { icon: FileText, color: "#2563eb", soft: "bg-blue-50 text-blue-800 ring-blue-600/20" },
  plastic: { icon: Milk, color: "#9333ea", soft: "bg-purple-50 text-purple-800 ring-purple-600/20" },
  trash: { icon: Trash2, color: "#dc2626", soft: "bg-red-50 text-red-800 ring-red-600/20" },
}

export const SAMPLES = ["cardboard", "glass", "metal", "paper", "plastic", "trash"].map((c) => ({
  category: c,
  url: `/samples/${c}.jpg`,
}))

export const pct = (x: number) => `${(x * 100).toFixed(x > 0.995 || x < 0.005 ? 0 : 1)}%`
