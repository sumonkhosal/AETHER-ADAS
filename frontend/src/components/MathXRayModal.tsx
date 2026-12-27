import React, { useEffect } from 'react'
import { Sigma, X } from 'lucide-react'
import type { TelemetryData } from '../types'

interface Props {
  open: boolean
  telemetry: TelemetryData | null
  selectedEntityId: string | null
  onClose: () => void
}

export const MathXRayModal: React.FC<Props> = ({
  open,
  telemetry,
  selectedEntityId,
  onClose,
}) => {
  useEffect(() => {
    if (!open) return
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open, onClose])

  if (!open) return null

  const ent =
    telemetry?.entities?.find((e) => e.id === selectedEntityId) || telemetry?.entities?.[0]
  const depth = telemetry?.depth
  const lanes = telemetry?.lanes

  return (
    <div
      onClick={onClose}
      className="fixed inset-0 z-50 bg-obsidian-950/80 backdrop-blur-md flex items-center justify-center p-4"
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="w-full max-w-5xl h-[84vh] rounded-2xl glass-panel border border-cyan-500/35 flex flex-col overflow-hidden shadow-2xl"
      >
        {/* Header */}
        <div className="px-5 py-3.5 border-b border-slate-800 flex items-center justify-between bg-obsidian-950/75">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-indigo-500/20 border border-indigo-400/50 flex items-center justify-center">
              <Sigma className="w-4 h-4 text-indigo-300" />
            </div>
            <div>
              <h2 className="text-sm font-bold text-slate-100">
                Live Mathematical & Algorithmic X-Ray (Explanation.pdf)
              </h2>
              <p className="text-[11px] font-mono text-slate-400">
                Real-time telemetry values substituted live into the pipeline equations · Frame #
                {telemetry?.frame_idx ?? 0}
              </p>
            </div>
          </div>
          <button
            type="button"
            aria-label="Close Math X-Ray"
            onClick={onClose}
            className="p-1.5 rounded-lg bg-obsidian-850 hover:bg-slate-800 border border-slate-700 text-slate-300 hover:text-white cursor-pointer"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* 6 Mathematical Pillars Grid */}
        <div className="flex-1 overflow-y-auto p-5 grid grid-cols-1 md:grid-cols-2 gap-4 font-mono text-xs">
          {/* 1. IoU & Greedy Matching */}
          <div className="rounded-xl bg-obsidian-900/85 border border-slate-800 p-4 space-y-2">
            <div className="text-cyan-300 font-semibold text-xs">
              §3 · Intersection over Union (IoU) & Greedy Matching
            </div>
            <div className="p-2.5 rounded-lg bg-obsidian-950 border border-slate-800/80 text-[11px] text-slate-200 leading-relaxed">
              IoU(A, B) = A_∩ / (A_A + A_B − A_∩)
              <br />
              Accept match (i, j) ⇔ S_ij ≥ τ_match ({telemetry?.config?.track_iou_thr?.toFixed(2)})
            </div>
            <div className="grid grid-cols-3 gap-2 text-[11px]">
              <div className="p-2 rounded bg-obsidian-950/70 border border-slate-800">
                <div className="text-[9px] text-slate-500">ACTIVE TRACKS</div>
                <div className="text-cyan-200 font-bold">{telemetry?.entities?.length ?? 0}</div>
              </div>
              <div className="p-2 rounded bg-obsidian-950/70 border border-slate-800">
                <div className="text-[9px] text-slate-500">LAST MATCH IoU</div>
                <div className="text-emerald-300 font-bold">
                  {ent ? ent.last_iou.toFixed(3) : '—'}
                </div>
              </div>
              <div className="p-2 rounded bg-obsidian-950/70 border border-slate-800">
                <div className="text-[9px] text-slate-500">DEDUP τ_dedup</div>
                <div className="text-slate-200 font-bold">0.70</div>
              </div>
            </div>
          </div>

          {/* 2. Kalman Filter State Estimation */}
          <div className="rounded-xl bg-obsidian-900/85 border border-slate-800 p-4 space-y-2">
            <div className="text-emerald-300 font-semibold text-xs">
              §4 · Recursive Kalman Filter {ent ? `(${ent.id} · ${ent.label})` : ''}
            </div>
            <div className="p-2.5 rounded-lg bg-obsidian-950 border border-slate-800/80 text-[11px] text-slate-200 leading-relaxed">
              x_k⁻ = F x_(k−1)⁺ , P_k⁻ = F P_(k−1)⁺ Fᵀ + Q
              <br />
              x_k⁺ = x_k⁻ + K_k (z_k − H x_k⁻)
            </div>
            {ent ? (
              <div className="grid grid-cols-2 gap-2 text-[11px]">
                <div className="p-2 rounded bg-obsidian-950/70 border border-slate-800">
                  <div className="text-[9px] text-slate-500">x_k⁺ = [cx, cy, vx, vy]ᵀ</div>
                  <div className="text-emerald-200">
                    [{ent.kalman_state.map((v) => v.toFixed(1)).join(', ')}]
                  </div>
                </div>
                <div className="p-2 rounded bg-obsidian-950/70 border border-slate-800">
                  <div className="text-[9px] text-slate-500">INNOVATION y_k & GAIN K_k</div>
                  <div className="text-amber-200">
                    y=[{ent.innovation.join(', ')}] · K={ent.kalman_gain[0].toFixed(3)}
                  </div>
                </div>
              </div>
            ) : (
              <div className="text-slate-500 text-[11px]">No tracked entity in frame yet.</div>
            )}
          </div>

          {/* 3. Road-Region Depth & Auto-Invert Correlation */}
          <div className="rounded-xl bg-obsidian-900/85 border border-slate-800 p-4 space-y-2">
            <div className="text-violet-300 font-semibold text-xs">
              §5 · Road-Region Depth Percentiles & Auto-Invert ρ
            </div>
            <div className="p-2.5 rounded-lg bg-obsidian-950 border border-slate-800/80 text-[11px] text-slate-200 leading-relaxed">
              d_obj = median{'{'}D(u,v) | v ∈ [y₂ − ⌊0.35h⌋, y₂]{'}'}
              <br />
              ρ = (1/N) Σ ỹ_i d̃_i  (ρ &gt; 0 ⇒ bigger = closer)
            </div>
            <div className="grid grid-cols-3 gap-2 text-[11px]">
              <div className="p-2 rounded bg-obsidian-950/70 border border-slate-800">
                <div className="text-[9px] text-slate-500">p30 / p60 (D_road)</div>
                <div className="text-cyan-200">
                  {depth?.p30.toFixed(2)} / {depth?.p60.toFixed(2)}
                </div>
              </div>
              <div className="p-2 rounded bg-obsidian-950/70 border border-slate-800">
                <div className="text-[9px] text-slate-500">PEARSON ρ (N={depth?.rho_samples})</div>
                <div className="text-violet-200 font-bold">{depth?.rho.toFixed(3)}</div>
              </div>
              <div className="p-2 rounded bg-obsidian-950/70 border border-slate-800">
                <div className="text-[9px] text-slate-500">INVERT LOCK</div>
                <div className="text-emerald-300">
                  {depth?.invert ? 'TRUE' : 'FALSE'} ({depth?.invert_locked ? 'LOCK' : 'EMA'})
                </div>
              </div>
            </div>
          </div>

          {/* 4. Planar Homography Matrix */}
          <div className="rounded-xl bg-obsidian-900/85 border border-slate-800 p-4 space-y-2">
            <div className="text-sky-300 font-semibold text-xs">
              §6 · Bird&apos;s-Eye-View Planar Homography H_(img→bev)
            </div>
            <div className="p-2.5 rounded-lg bg-obsidian-950 border border-slate-800/80 text-[11px] text-slate-200">
              p&apos; ∼ H p ,  x&apos; = u&apos;/w&apos; ,  y&apos; = v&apos;/w&apos;
            </div>
            {lanes?.H_img2bev && (
              <div className="p-2 rounded bg-obsidian-950/80 border border-slate-800 text-[10px] text-sky-200 space-y-1">
                {lanes.H_img2bev.map((row, r) => (
                  <div key={r} className="grid grid-cols-3 gap-2 tabular-nums">
                    {row.map((v, c) => (
                      <span key={c}>{v.toFixed(4)}</span>
                    ))}
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* 5. Hough Transform Lane Proposals */}
          <div className="rounded-xl bg-obsidian-900/85 border border-slate-800 p-4 space-y-2">
            <div className="text-amber-300 font-semibold text-xs">
              §7 · Probabilistic Hough Transform Proposals
            </div>
            <div className="p-2.5 rounded-lg bg-obsidian-950 border border-slate-800/80 text-[11px] text-slate-200 leading-relaxed">
              ρ(θ) = x_i cos(θ) + y_i sin(θ)
              <br />
              Keep near-vertical BEV segments (|Δy| ≥ 20 px) → Morph Close/Dilate
            </div>
            <div className="grid grid-cols-3 gap-2 text-[11px]">
              <div className="p-2 rounded bg-obsidian-950/70 border border-slate-800">
                <div className="text-[9px] text-slate-500">HOUGH SEGMENTS</div>
                <div className="text-amber-200 font-bold">{lanes?.hough_lines ?? 0}</div>
              </div>
              <div className="p-2 rounded bg-obsidian-950/70 border border-slate-800">
                <div className="text-[9px] text-slate-500">LEFT PIXELS</div>
                <div className="text-cyan-200 font-bold">{lanes?.left_px ?? 0}</div>
              </div>
              <div className="p-2 rounded bg-obsidian-950/70 border border-slate-800">
                <div className="text-[9px] text-slate-500">RIGHT PIXELS</div>
                <div className="text-indigo-200 font-bold">{lanes?.right_px ?? 0}</div>
              </div>
            </div>
          </div>

          {/* 6. Sliding Window & Quadratic Polynomial Least-Squares */}
          <div className="rounded-xl bg-obsidian-900/85 border border-slate-800 p-4 space-y-2">
            <div className="text-pink-300 font-semibold text-xs">
              §8 · Sliding Windows & Least-Squares Quadratic Fit
            </div>
            <div className="p-2.5 rounded-lg bg-obsidian-950 border border-slate-800/80 text-[11px] text-slate-200 leading-relaxed">
              β̂ = (AᵀA)⁻¹ Aᵀ x ,  x_center(y) = ½(x_left(y) + x_right(y))
            </div>
            <div className="p-2 rounded bg-obsidian-950/80 border border-slate-800 text-[10px] space-y-1 text-slate-200">
              <div className="text-cyan-300">
                x_L(y) ={' '}
                {lanes?.left_fit
                  ? `${lanes.left_fit[0].toExponential(2)}y² + ${lanes.left_fit[1].toFixed(3)}y + ${lanes.left_fit[2].toFixed(1)}`
                  : 'Searching…'}
              </div>
              <div className="text-indigo-300">
                x_R(y) ={' '}
                {lanes?.right_fit
                  ? `${lanes.right_fit[0].toExponential(2)}y² + ${lanes.right_fit[1].toFixed(3)}y + ${lanes.right_fit[2].toFixed(1)}`
                  : 'Searching…'}
              </div>
              <div className="text-emerald-300 pt-0.5">
                Ego Offset = {lanes ? `${lanes.lateral_offset_m >= 0 ? '+' : ''}${lanes.lateral_offset_m.toFixed(3)} m` : '—'} ·
                Curvature R = {lanes ? (lanes.curvature_radius_m > 2500 ? '∞ (Straight)' : `${lanes.curvature_radius_m.toFixed(0)} m`) : '—'}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
