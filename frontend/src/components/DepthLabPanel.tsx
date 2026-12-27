import React from 'react'
import { Activity, Lock, Unlock, Waves } from 'lucide-react'
import type { PipelineConfig, TelemetryData } from '../types'
import { VideoStreamCanvas } from './VideoStreamCanvas'

interface Props {
  telemetry: TelemetryData | null
  onUpdateConfig: (patch: Partial<PipelineConfig>) => void
  onResetInvert: () => void
}

const COLORMAPS: Array<PipelineConfig['depth_colormap']> = [
  'turbo',
  'inferno',
  'plasma',
  'viridis',
  'magma',
]

export const DepthLabPanel: React.FC<Props> = ({
  telemetry,
  onUpdateConfig,
  onResetInvert,
}) => {
  const depth = telemetry?.depth
  const hist = depth?.histogram
  const cmap = telemetry?.config?.depth_colormap || 'turbo'

  return (
    <div className="relative w-full h-full rounded-xl overflow-hidden glass-panel flex flex-col select-none">
      {/* Header Overlay */}
      <div className="flex items-center justify-between px-3 py-1.5 border-b border-slate-800/80 bg-obsidian-950/75">
        <div className="flex items-center gap-1.5">
          <Waves className="w-3.5 h-3.5 text-violet-400" />
          <span className="text-[11px] font-semibold tracking-wider uppercase text-violet-100">
            Depth Anything V2
          </span>
          {depth && (
            <span
              className={`ml-1 px-1.5 py-0.5 rounded text-[9px] font-mono border ${
                depth.invert
                  ? 'bg-violet-500/20 border-violet-400/40 text-violet-200'
                  : 'bg-sky-500/20 border-sky-400/40 text-sky-200'
              }`}
            >
              {depth.invert ? 'INV: BIG=CLOSE' : 'STD: SMALL=CLOSE'}
            </span>
          )}
        </div>

        <div className="flex items-center gap-1">
          {COLORMAPS.map((m) => (
            <button
              key={m}
              onClick={() => onUpdateConfig({ depth_colormap: m })}
              className={`px-1.5 py-0.5 rounded text-[9px] uppercase font-mono transition-colors ${
                cmap === m
                  ? 'bg-violet-500/30 text-violet-100 border border-violet-400/50'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              {m.slice(0, 3)}
            </button>
          ))}
        </div>
      </div>

      {/* Depth Feed */}
      <div className="relative flex-1 min-h-0 bg-obsidian-950 overflow-hidden">
        <VideoStreamCanvas stream="depth" className="w-full h-full" fit="fill" />

        {/* Floating Road-Region Depth Histogram + p30 / p60 Cutoff Overlay */}
        {hist && (
          <div className="absolute bottom-2 left-2 right-2 px-2.5 py-1.5 rounded-lg bg-obsidian-950/85 border border-slate-700/60 backdrop-blur-md">
            <div className="flex items-center justify-between text-[9px] font-mono mb-1">
              <span className="text-slate-300 flex items-center gap-1">
                <Activity className="w-3 h-3 text-violet-400" />
                ROAD DEPTH D_road
              </span>
              <div className="flex items-center gap-2.5">
                <span className="text-cyan-300">p30={depth?.p30.toFixed(2)}</span>
                <span className="text-amber-300">p60={depth?.p60.toFixed(2)}</span>
                <span className="text-emerald-300">
                  ρ={depth?.rho.toFixed(2)} (n={depth?.rho_samples})
                </span>
                <button
                  onClick={onResetInvert}
                  title="Unlock and re-calibrate auto-invert correlation"
                  className="flex items-center gap-0.5 px-1.5 py-0.5 rounded bg-slate-800/80 hover:bg-violet-500/30 text-slate-200 border border-slate-700"
                >
                  {depth?.invert_locked ? (
                    <Lock className="w-2.5 h-2.5 text-amber-300" />
                  ) : (
                    <Unlock className="w-2.5 h-2.5 text-emerald-300" />
                  )}
                  <span>{depth?.invert_locked ? 'LOCKED' : 'WARMUP'}</span>
                </button>
              </div>
            </div>

            <div className="relative h-7 flex items-end gap-[2px]">
              {hist.bins.map((v, i) => (
                <div
                  key={i}
                  className="flex-1 rounded-t-sm bg-gradient-to-t from-violet-600/80 to-cyan-400/90"
                  style={{ height: `${Math.max(8, Math.round(v * 100))}%` }}
                />
              ))}
              {/* p30 laser line */}
              <div
                style={{ left: `${hist.p30_pos * 100}%` }}
                className="absolute top-0 bottom-0 w-0.5 bg-cyan-300 shadow-[0_0_8px_#22d3ee]"
                title="p30 Road Depth Percentile"
              />
              {/* p60 laser line */}
              <div
                style={{ left: `${hist.p60_pos * 100}%` }}
                className="absolute top-0 bottom-0 w-0.5 bg-amber-300 shadow-[0_0_8px_#fbbf24]"
                title="p60 Road Depth Percentile"
              />
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
