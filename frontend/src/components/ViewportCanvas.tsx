import React, { useEffect, useRef, useState } from 'react'
import {
  Crosshair,
  MoveHorizontal,
  RotateCcw,
  Upload,
  Video,
} from 'lucide-react'
import type { PipelineConfig, TelemetryData } from '../types'
import type { StreamName } from '../utils/videoHub'
import { VideoStreamCanvas } from './VideoStreamCanvas'

interface Props {
  telemetry: TelemetryData | null
  wipeMode?: boolean
  selectedEntityId: string | null
  onSelectEntity: (id: string | null) => void
  onUpdateConfig: (patch: Partial<PipelineConfig>) => void
  onDropVideo: (file: File) => void
}

const BEV_PRESETS: Record<string, { label: string; pts: number[][] }> = {
  default: {
    label: 'Default',
    pts: [
      [0.43, 0.62],
      [0.57, 0.62],
      [0.93, 0.98],
      [0.07, 0.98],
    ],
  },
  urban_dashcam: {
    label: 'Urban',
    pts: [
      [0.4, 0.58],
      [0.6, 0.58],
      [0.92, 0.94],
      [0.08, 0.94],
    ],
  },
  wide_hood: {
    label: 'Wide Hood',
    pts: [
      [0.38, 0.6],
      [0.62, 0.6],
      [0.9, 0.86],
      [0.1, 0.86],
    ],
  },
  highway_narrow: {
    label: 'Highway',
    pts: [
      [0.45, 0.63],
      [0.55, 0.63],
      [0.86, 0.96],
      [0.14, 0.96],
    ],
  },
}

const CORNER_LABELS = ['TL', 'TR', 'BR', 'BL']

export const ViewportCanvas: React.FC<Props> = ({
  telemetry,
  wipeMode = false,
  selectedEntityId,
  onSelectEntity,
  onUpdateConfig,
  onDropVideo,
}) => {
  const boxRef = useRef<HTMLDivElement | null>(null)
  const [calibratingBev, setCalibratingBev] = useState(false)
  const [dragCorner, setDragCorner] = useState<number | null>(null)
  const [localPts, setLocalPts] = useState<number[][]>(BEV_PRESETS.default.pts)
  const [wipePercent, setWipePercent] = useState(50)
  const [wipePair, setWipePair] = useState<'ann_depth' | 'raw_depth' | 'ann_raw'>('ann_depth')
  const [draggingWipe, setDraggingWipe] = useState(false)
  const [isDragOver, setIsDragOver] = useState(false)

  useEffect(() => {
    if (dragCorner === null && telemetry?.config?.bev_src_points?.length === 4) {
      setLocalPts(telemetry.config.bev_src_points)
    }
  }, [telemetry?.config?.bev_src_points, dragCorner])

  const handlePointerMove = (e: React.PointerEvent) => {
    const el = boxRef.current
    if (!el) return
    const rect = el.getBoundingClientRect()
    const nx = Math.max(0.02, Math.min(0.98, (e.clientX - rect.left) / rect.width))
    const ny = Math.max(0.05, Math.min(0.99, (e.clientY - rect.top) / rect.height))

    if (draggingWipe && wipeMode) {
      setWipePercent(Math.round(nx * 1000) / 10)
      return
    }
    if (dragCorner !== null && calibratingBev) {
      setLocalPts((prev) => {
        const next = prev.map((p, idx) =>
          idx === dragCorner ? [Number(nx.toFixed(3)), Number(ny.toFixed(3))] : p,
        )
        return next
      })
    }
  }

  const handlePointerUp = () => {
    if (dragCorner !== null) {
      onUpdateConfig({ bev_src_points: localPts })
      setDragCorner(null)
    }
    if (draggingWipe) setDraggingWipe(false)
  }

  // Click-to-inspect any tracked entity directly on the video feed
  const handleViewportClick = (e: React.MouseEvent) => {
    if (calibratingBev || wipeMode) return
    const el = boxRef.current
    const entities = telemetry?.entities
    const procSize = telemetry?.proc_size
    if (!el || !entities || !procSize) return

    const rect = el.getBoundingClientRect()
    const px = ((e.clientX - rect.left) / rect.width) * procSize[0]
    const py = ((e.clientY - rect.top) / rect.height) * procSize[1]

    const hit = entities.find((ent) => {
      const [x1, y1, x2, y2] = ent.bbox
      return px >= x1 && px <= x2 && py >= y1 && py <= y2
    })
    onSelectEntity(hit ? (hit.id === selectedEntityId ? null : hit.id) : null)
  }

  const leftStream: StreamName = wipePair === 'raw_depth' ? 'raw' : 'annotated'
  const rightStream: StreamName = wipePair === 'ann_raw' ? 'raw' : 'depth'

  const alertLevel = telemetry?.situation?.alert_level || 'NOMINAL'

  return (
    <div
      className={`relative w-full h-full rounded-xl overflow-hidden glass-panel flex flex-col select-none ${
        alertLevel === 'CRITICAL_AEB' ? 'aeb-critical border-rose-500/70' : ''
      }`}
      onDragOver={(e) => {
        e.preventDefault()
        setIsDragOver(true)
      }}
      onDragLeave={() => setIsDragOver(false)}
      onDrop={(e) => {
        e.preventDefault()
        setIsDragOver(false)
        const f = e.dataTransfer.files?.[0]
        if (f) onDropVideo(f)
      }}
    >
      {/* Video Container */}
      <div
        ref={boxRef}
        onClick={handleViewportClick}
        onPointerMove={handlePointerMove}
        onPointerUp={handlePointerUp}
        onPointerLeave={handlePointerUp}
        className="relative flex-1 w-full h-full bg-obsidian-950 overflow-hidden flex items-center justify-center"
      >
        {!wipeMode ? (
          <VideoStreamCanvas stream="annotated" className="w-full h-full" fit="fill" />
        ) : (
          <div className="relative w-full h-full">
            {/* Base Right Layer */}
            <div className="absolute inset-0">
              <VideoStreamCanvas stream={rightStream} className="w-full h-full" fit="fill" />
            </div>
            {/* Clipped Left Layer */}
            <div
              className="absolute inset-0 overflow-hidden"
              style={{ clipPath: `inset(0 ${100 - wipePercent}% 0 0)` }}
            >
              <VideoStreamCanvas stream={leftStream} className="w-full h-full" fit="fill" />
            </div>

            {/* Draggable Vertical Curtain Divider */}
            <div
              onPointerDown={(e) => {
                e.stopPropagation()
                setDraggingWipe(true)
              }}
              style={{ left: `${wipePercent}%` }}
              className="absolute top-0 bottom-0 w-0.5 bg-cyan-300 shadow-[0_0_16px_#22d3ee] cursor-ew-resize z-20"
            >
              <div className="absolute top-1/2 -translate-x-1/2 -translate-y-1/2 w-8 h-8 rounded-full bg-obsidian-950/90 border-2 border-cyan-400 flex items-center justify-center shadow-glowCyan">
                <MoveHorizontal className="w-4 h-4 text-cyan-300" />
              </div>
            </div>

            {/* Wipe Labels */}
            <div className="absolute bottom-3 left-3 px-2.5 py-1 rounded bg-obsidian-950/80 border border-cyan-500/40 text-[10px] font-mono text-cyan-200">
              {wipePair === 'raw_depth' ? 'RAW RGB CAMERA' : 'ADAS PERCEPTION HUD'}
            </div>
            <div className="absolute bottom-3 right-3 px-2.5 py-1 rounded bg-obsidian-950/80 border border-violet-500/40 text-[10px] font-mono text-violet-200">
              {wipePair === 'ann_raw' ? 'RAW RGB CAMERA' : 'DEPTH ANYTHING V2 FIELD'}
            </div>
          </div>
        )}

        {/* Interactive 4-Point BEV Homography Calibrator Overlay */}
        {calibratingBev && !wipeMode && (
          <svg
            viewBox="0 0 100 100"
            preserveAspectRatio="none"
            className="absolute inset-0 w-full h-full z-20"
          >
            <polygon
              points={localPts.map(([x, y]) => `${x * 100},${y * 100}`).join(' ')}
              fill="rgba(34, 211, 238, 0.16)"
              stroke="#22d3ee"
              strokeWidth="0.45"
              strokeDasharray="1.5,1"
            />
            {localPts.map(([x, y], idx) => (
              <g
                key={idx}
                className="cursor-move"
                onPointerDown={(e) => {
                  e.stopPropagation()
                  setDragCorner(idx)
                }}
              >
                <circle
                  cx={x * 100}
                  cy={y * 100}
                  r="2.4"
                  fill="rgba(8, 12, 22, 0.85)"
                  stroke="#22d3ee"
                  strokeWidth="0.6"
                />
                <circle cx={x * 100} cy={y * 100} r="0.8" fill="#67e8f9" />
              </g>
            ))}
          </svg>
        )}

        {/* Draggable Corner Labels */}
        {calibratingBev && !wipeMode && (
          <div className="pointer-events-none absolute inset-0 z-20">
            {localPts.map(([x, y], idx) => (
              <div
                key={idx}
                style={{ left: `${x * 100}%`, top: `${y * 100}%` }}
                className="absolute -translate-x-1/2 -translate-y-7 px-1.5 py-0.5 rounded bg-obsidian-950/90 border border-cyan-400/60 text-[9px] font-mono text-cyan-200"
              >
                {CORNER_LABELS[idx]} ({x.toFixed(2)},{y.toFixed(2)})
              </div>
            ))}
          </div>
        )}

        {/* Drag-and-Drop Overlay */}
        {isDragOver && (
          <div className="absolute inset-0 z-30 bg-cyan-950/80 backdrop-blur-sm border-2 border-dashed border-cyan-400 flex flex-col items-center justify-center gap-2">
            <Upload className="w-10 h-10 text-cyan-300 animate-bounce" />
            <div className="text-sm font-semibold text-cyan-100">Drop Driving Video to Analyze Live</div>
            <div className="text-xs text-cyan-300/80 font-mono">MP4 · AVI · MOV · MKV</div>
          </div>
        )}
      </div>

      {/* Floating Top-Left Feed Status Badge */}
      <div className="absolute top-2.5 left-2.5 flex items-center gap-2 pointer-events-none z-10">
        <div className="px-2.5 py-1 rounded-lg bg-obsidian-950/80 border border-slate-700/70 backdrop-blur-md flex items-center gap-1.5">
          <Video className="w-3.5 h-3.5 text-cyan-400" />
          <span className="text-[11px] font-semibold tracking-wider uppercase text-slate-100">
            {wipeMode ? 'Split Wipe Comparator' : 'Perception HUD'}
          </span>
          {telemetry?.source_name && (
            <span className="text-[10px] font-mono text-slate-400 max-w-[160px] truncate">
              · {telemetry.source_name}
            </span>
          )}
        </div>

        {alertLevel === 'CRITICAL_AEB' && (
          <div className="px-2.5 py-1 rounded-lg bg-rose-600/90 border border-rose-300 text-[11px] font-bold tracking-wider text-white animate-pulse">
            ⚠ AEB COLLISION ALERT
          </div>
        )}
      </div>

      {/* Floating Top-Right Toolbar */}
      <div className="absolute top-2.5 right-2.5 flex items-center gap-1.5 z-20">
        {wipeMode ? (
          <div className="flex items-center bg-obsidian-950/85 border border-slate-700/70 rounded-lg p-0.5 backdrop-blur-md">
            {(
              [
                ['ann_depth', 'HUD ↔ Depth'],
                ['raw_depth', 'RGB ↔ Depth'],
                ['ann_raw', 'HUD ↔ RGB'],
              ] as const
            ).map(([k, lab]) => (
              <button
                key={k}
                onClick={() => setWipePair(k)}
                className={`px-2 py-0.5 rounded text-[10px] font-medium transition-all ${
                  wipePair === k
                    ? 'bg-cyan-500/25 text-cyan-200 border border-cyan-400/40'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                {lab}
              </button>
            ))}
          </div>
        ) : (
          <>
            <button
              onClick={() => setCalibratingBev((v) => !v)}
              className={`px-2.5 py-1 rounded-lg border text-[10px] font-semibold flex items-center gap-1.5 backdrop-blur-md transition-all ${
                calibratingBev
                  ? 'bg-cyan-500/30 border-cyan-300 text-cyan-100 shadow-glowCyan'
                  : 'bg-obsidian-950/80 border-slate-700/60 text-slate-300 hover:border-cyan-400/50'
              }`}
            >
              <Crosshair className="w-3.5 h-3.5" />
              <span>{calibratingBev ? 'Done BEV Calib' : 'BEV Calib'}</span>
            </button>

            {calibratingBev && (
              <div className="flex items-center gap-1 bg-obsidian-950/90 border border-cyan-500/40 rounded-lg p-0.5 backdrop-blur-md">
                {Object.entries(BEV_PRESETS).map(([key, p]) => (
                  <button
                    key={key}
                    onClick={() => {
                      setLocalPts(p.pts)
                      onUpdateConfig({ bev_src_points: p.pts })
                    }}
                    className="px-1.5 py-0.5 rounded text-[10px] text-slate-300 hover:bg-cyan-500/20 hover:text-cyan-200"
                  >
                    {p.label}
                  </button>
                ))}
                <button
                  onClick={() => {
                    setLocalPts(BEV_PRESETS.default.pts)
                    onUpdateConfig({ bev_src_points: BEV_PRESETS.default.pts })
                  }}
                  title="Reset Homography"
                  className="p-1 text-slate-400 hover:text-cyan-300"
                >
                  <RotateCcw className="w-3 h-3" />
                </button>
              </div>
            )}
          </>
        )}
      </div>

      {/* Subtle Bottom Click Hint */}
      {!wipeMode && !calibratingBev && (
        <div className="absolute bottom-2 left-2.5 px-2 py-0.5 rounded bg-obsidian-950/70 border border-slate-800/70 text-[10px] font-mono text-slate-400 pointer-events-none">
          Click any tracked box to inspect Kalman state · Drop video to load
        </div>
      )}
    </div>
  )
}
