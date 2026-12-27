import React from 'react'
import { GitBranch, ScanLine } from 'lucide-react'
import type { BevXrayStage, PipelineConfig, TelemetryData } from '../types'
import { VideoStreamCanvas } from './VideoStreamCanvas'

interface Props {
  telemetry: TelemetryData | null
  onUpdateConfig: (patch: Partial<PipelineConfig>) => void
}

const STAGES: Array<{ key: BevXrayStage; label: string }> = [
  { key: 'composite', label: 'Fusion' },
  { key: 'raw', label: 'Raw BEV' },
  { key: 'edges', label: 'Canny' },
  { key: 'hough', label: 'Hough' },
  { key: 'windows', label: '9-Win' },
  { key: 'poly', label: 'Poly' },
]

export const BevLabPanel: React.FC<Props> = ({ telemetry, onUpdateConfig }) => {
  const lanes = telemetry?.lanes
  const stage = telemetry?.config?.bev_xray_stage || 'composite'

  return (
    <div className="relative w-full h-full rounded-xl overflow-hidden glass-panel flex flex-col select-none">
      {/* Header + X-Ray Stage Selector */}
      <div className="flex items-center justify-between px-3 py-1.5 border-b border-slate-800/80 bg-obsidian-950/75 gap-2">
        <div className="flex items-center gap-1.5 shrink-0">
          <ScanLine className="w-3.5 h-3.5 text-cyan-400" />
          <span className="text-[11px] font-semibold tracking-wider uppercase text-cyan-100">
            BEV Lane X-Ray
          </span>
          <span
            className={`px-1.5 py-0.5 rounded text-[9px] font-mono border ${
              lanes?.ok
                ? 'bg-emerald-500/20 border-emerald-400/40 text-emerald-300'
                : 'bg-amber-500/20 border-amber-400/40 text-amber-300'
            }`}
          >
            {lanes?.ok ? 'LOCK' : 'SEARCH'}
          </span>
        </div>

        <div className="flex items-center gap-0.5 bg-obsidian-900/90 border border-slate-800 rounded-md p-0.5 overflow-x-auto">
          {STAGES.map((st) => (
            <button
              key={st.key}
              onClick={() => onUpdateConfig({ bev_xray_stage: st.key })}
              className={`px-1.5 py-0.5 rounded text-[9px] font-mono whitespace-nowrap transition-colors ${
                stage === st.key
                  ? 'bg-cyan-500/30 text-cyan-100 border border-cyan-400/50'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              {st.label}
            </button>
          ))}
        </div>
      </div>

      {/* BEV Stream + Bottom Telemetry Bar */}
      <div className="relative flex-1 min-h-0 bg-obsidian-950 flex items-center justify-center overflow-hidden">
        <VideoStreamCanvas stream="bev" className="h-full w-full" fit="contain" />

        {/* Compact Lane Polynomial & Histogram Overlay */}
        {lanes && (
          <div className="absolute bottom-2 left-2 right-2 px-2.5 py-1.5 rounded-lg bg-obsidian-950/85 border border-slate-700/60 backdrop-blur-md">
            <div className="flex items-center justify-between text-[9px] font-mono mb-1">
              <span className="text-cyan-300 flex items-center gap-1">
                <GitBranch className="w-3 h-3" />
                HOUGH={lanes.hough_lines} · PX(L/R)={lanes.left_px}/{lanes.right_px}
              </span>
              <span className="text-emerald-300">
                OFFSET {lanes.lateral_offset_m >= 0 ? '+' : ''}
                {lanes.lateral_offset_m.toFixed(2)}m · R=
                {lanes.curvature_radius_m > 2500 ? '∞' : `${Math.round(lanes.curvature_radius_m)}m`}
              </span>
            </div>
            {/* Bottom-half horizontal histogram h(x) */}
            <div className="h-5 flex items-end gap-[2px]">
              {(lanes.histogram || []).map((val, idx) => (
                <div
                  key={idx}
                  className={`flex-1 rounded-t-sm ${
                    idx < 16 ? 'bg-cyan-400/80' : 'bg-indigo-400/80'
                  }`}
                  style={{ height: `${Math.max(8, Math.round(val * 100))}%` }}
                />
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
