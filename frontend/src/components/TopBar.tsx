import React, { useState } from 'react'
import {
  Box,
  Camera,
  ChevronDown,
  Cpu,
  Film,
  FolderOpen,
  LayoutGrid,
  Microscope,
  Radio,
  Sigma,
  SplitSquareHorizontal,
  Volume2,
  VolumeX,
  Webcam,
} from 'lucide-react'
import type { LayoutMode, ScenarioItem, TelemetryData } from '../types'

interface Props {
  telemetry: TelemetryData | null
  scenarios: ScenarioItem[]
  layout: LayoutMode
  audioEnabled: boolean
  onChangeLayout: (mode: LayoutMode) => void
  onSelectScenario: (path: string) => void
  onPickLocalVideo: () => void
  onOpenWebcam: () => void
  onToggleAudio: () => void
  onToggleRecording: () => void
  onTakeSnapshot: () => void
  onOpenMathModal: () => void
}

export const TopBar: React.FC<Props> = ({
  telemetry,
  scenarios,
  layout,
  audioEnabled,
  onChangeLayout,
  onSelectScenario,
  onPickLocalVideo,
  onOpenWebcam,
  onToggleAudio,
  onToggleRecording,
  onTakeSnapshot,
  onOpenMathModal,
}) => {
  const [menuOpen, setMenuOpen] = useState(false)
  const recording = Boolean(telemetry?.recording)
  const fps = telemetry?.fps ?? 0
  const gpu = telemetry?.models?.gpu_name || telemetry?.gpu_name || 'GPU'

  return (
    <header className="h-12 shrink-0 px-3 bg-obsidian-950/95 border-b border-slate-800/85 flex items-center justify-between gap-2 z-40 select-none">
      {/* Left: Brand + Scenario Switcher */}
      <div className="flex items-center gap-2.5 min-w-0">
        <div className="flex items-center gap-2 pr-2.5 border-r border-slate-800">
          <div className="relative w-7 h-7 rounded-lg bg-gradient-to-br from-cyan-400 via-sky-500 to-indigo-600 flex items-center justify-center shadow-glowCyan">
            <Radio className="w-4 h-4 text-obsidian-950 stroke-[2.5]" />
          </div>
          <div className="leading-none">
            <div className="text-xs font-bold tracking-[0.16em] text-slate-100">AETHER ADAS</div>
            <div className="text-[9px] font-mono tracking-wider text-cyan-400/90">
              PERCEPTION STUDIO
            </div>
          </div>
        </div>

        {/* Scenario Dropdown */}
        <div className="relative">
          <button
            onClick={() => setMenuOpen((v) => !v)}
            className="h-8 px-2.5 rounded-lg bg-obsidian-850 hover:bg-obsidian-800 border border-slate-700/70 hover:border-cyan-500/50 flex items-center gap-2 text-xs text-slate-200 transition-all"
          >
            <Film className="w-3.5 h-3.5 text-cyan-400 shrink-0" />
            <span className="max-w-[175px] truncate font-medium">
              {telemetry?.source_name || 'Select Scenario'}
            </span>
            <ChevronDown className="w-3.5 h-3.5 text-slate-400" />
          </button>

          {menuOpen && (
            <>
              <div className="fixed inset-0 z-40" onClick={() => setMenuOpen(false)} />
              <div className="absolute left-0 mt-2 w-[380px] rounded-xl glass-panel border border-cyan-500/30 p-2 z-50 shadow-2xl">
                <div className="flex items-center justify-between px-2 py-1.5 mb-1 border-b border-slate-800">
                  <span className="text-[10px] font-mono uppercase tracking-wider text-cyan-300">
                    Driving Scenarios ({scenarios.length})
                  </span>
                  <div className="flex items-center gap-1">
                    <button
                      onClick={() => {
                        setMenuOpen(false)
                        onPickLocalVideo()
                      }}
                      className="px-2 py-1 rounded bg-cyan-500/20 hover:bg-cyan-500/30 border border-cyan-400/40 text-[10px] text-cyan-100 flex items-center gap-1"
                    >
                      <FolderOpen className="w-3 h-3" />
                      Open File
                    </button>
                    <button
                      onClick={() => {
                        setMenuOpen(false)
                        onOpenWebcam()
                      }}
                      className="px-2 py-1 rounded bg-emerald-500/20 hover:bg-emerald-500/30 border border-emerald-400/40 text-[10px] text-emerald-100 flex items-center gap-1"
                    >
                      <Webcam className="w-3 h-3" />
                      Webcam
                    </button>
                  </div>
                </div>

                <div className="max-h-[380px] overflow-y-auto space-y-1.5 pr-0.5">
                  {scenarios.map((sc) => (
                    <button
                      key={sc.path}
                      onClick={() => {
                        setMenuOpen(false)
                        onSelectScenario(sc.path)
                      }}
                      className={`w-full text-left p-1.5 rounded-lg border flex items-center gap-2.5 transition-all ${
                        sc.filename === telemetry?.source_name
                          ? 'bg-cyan-500/15 border-cyan-400/60'
                          : 'bg-obsidian-900/70 border-slate-800 hover:border-slate-600'
                      }`}
                    >
                      <img
                        src={`/api/scenarios/${encodeURIComponent(sc.filename)}/thumb`}
                        alt={sc.title}
                        className="w-24 h-14 object-cover rounded border border-slate-700/80 shrink-0 bg-obsidian-950"
                      />
                      <div className="min-w-0 flex-1">
                        <div className="flex items-center justify-between gap-1">
                          <span className="text-xs font-semibold text-slate-100 truncate">
                            {sc.title}
                          </span>
                          <span className="px-1.5 py-0.5 rounded bg-slate-800 text-[9px] font-mono text-cyan-300 shrink-0">
                            {sc.tag}
                          </span>
                        </div>
                        <p className="text-[10px] text-slate-400 line-clamp-2 mt-0.5 leading-snug">
                          {sc.desc}
                        </p>
                        <div className="text-[9px] font-mono text-slate-500 mt-1">
                          {sc.width}×{sc.height} · {sc.fps}fps · {sc.duration_s}s ({sc.frames}f)
                        </div>
                      </div>
                    </button>
                  ))}
                </div>
              </div>
            </>
          )}
        </div>
      </div>

      {/* Center: Studio Layout Mode Switcher */}
      <div className="flex items-center bg-obsidian-900 border border-slate-800 rounded-lg p-0.5">
        {(
          [
            ['matrix', 'Command Matrix', LayoutGrid],
            ['world3d', '3D FSD World', Box],
            ['wipe', 'Wipe Compare', SplitSquareHorizontal],
            ['lab', 'Lab X-Ray', Microscope],
          ] as const
        ).map(([key, label, Icon]) => (
          <button
            key={key}
            onClick={() => onChangeLayout(key)}
            className={`px-2.5 py-1 rounded-md text-[11px] font-medium flex items-center gap-1.5 transition-all ${
              layout === key
                ? 'bg-cyan-500/20 text-cyan-200 border border-cyan-400/40 shadow-glowCyan'
                : 'text-slate-400 hover:text-slate-200 border border-transparent'
            }`}
          >
            <Icon className="w-3.5 h-3.5" />
            <span className="hidden xl:inline">{label}</span>
          </button>
        ))}
      </div>

      {/* Right: Math X-Ray, Audio, Snapshot, Record, GPU Telemetry */}
      <div className="flex items-center gap-1.5">
        <button
          onClick={onOpenMathModal}
          title="Live Mathematical & Algorithmic Equations (Explanation.pdf)"
          className="h-8 px-2.5 rounded-lg bg-indigo-500/15 hover:bg-indigo-500/25 border border-indigo-400/40 text-indigo-200 text-[11px] font-medium flex items-center gap-1.5 transition-all"
        >
          <Sigma className="w-3.5 h-3.5" />
          <span className="hidden lg:inline">Math X-Ray</span>
        </button>

        <button
          onClick={onToggleAudio}
          title={audioEnabled ? 'Mute cockpit radar chimes' : 'Enable cockpit radar chimes'}
          className={`h-8 w-8 rounded-lg border flex items-center justify-center transition-all ${
            audioEnabled
              ? 'bg-amber-500/20 border-amber-400/50 text-amber-200'
              : 'bg-obsidian-850 border-slate-700/70 text-slate-400 hover:text-slate-200'
          }`}
        >
          {audioEnabled ? <Volume2 className="w-3.5 h-3.5" /> : <VolumeX className="w-3.5 h-3.5" />}
        </button>

        <button
          onClick={onTakeSnapshot}
          title="Save Annotated + Depth + BEV PNG snapshots to output/"
          className="h-8 w-8 rounded-lg bg-obsidian-850 hover:bg-obsidian-800 border border-slate-700/70 text-slate-300 hover:text-cyan-300 flex items-center justify-center transition-all"
        >
          <Camera className="w-3.5 h-3.5" />
        </button>

        <button
          onClick={onToggleRecording}
          title="Record Windows-safe AVI + MP4 (Annotated, RGB|Depth, BEV)"
          className={`h-8 px-2.5 rounded-lg border text-[11px] font-mono font-semibold flex items-center gap-1.5 transition-all ${
            recording
              ? 'bg-rose-600/90 border-rose-300 text-white shadow-glowRed'
              : 'bg-obsidian-850 hover:bg-obsidian-800 border-slate-700/70 text-slate-200'
          }`}
        >
          <span
            className={`w-2 h-2 rounded-full ${
              recording ? 'bg-white animate-ping' : 'bg-rose-500'
            }`}
          />
          <span>{recording ? `REC ${telemetry?.recorded_frames ?? 0}f` : 'REC'}</span>
        </button>

        <div className="hidden md:flex items-center gap-2 h-8 px-2.5 rounded-lg bg-obsidian-900 border border-slate-800 font-mono text-[10px]">
          <Cpu className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
          <span className="text-slate-300 max-w-[125px] truncate" title={gpu}>
            {gpu.replace('NVIDIA GeForce ', '').replace(' Laptop GPU', '')}
          </span>
          <span className="text-cyan-300 font-semibold tabular-nums">{fps.toFixed(1)} FPS</span>
        </div>
      </div>
    </header>
  )
}
