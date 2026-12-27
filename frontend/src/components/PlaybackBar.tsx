import React from 'react'
import {
  AlertTriangle,
  Pause,
  Play,
  Repeat,
  SkipBack,
  SkipForward,
} from 'lucide-react'
import type { PipelineConfig, TelemetryData } from '../types'

interface Props {
  telemetry: TelemetryData | null
  onPlayback: (action: string, extra?: { frame?: number; delta?: number }) => void
  onUpdateConfig: (patch: Partial<PipelineConfig>) => void
}

export const PlaybackBar: React.FC<Props> = ({
  telemetry,
  onPlayback,
  onUpdateConfig,
}) => {
  const playing = Boolean(telemetry?.playing)
  const frameIdx = telemetry?.frame_idx ?? 0
  const totalFrames = telemetry?.total_frames ?? 0
  const fpsIn = telemetry?.source_fps || 24
  const isWebcam = telemetry?.source_mode === 'webcam'
  const loop = telemetry?.config?.loop_video ?? true
  const events = telemetry?.events || []

  const pct = totalFrames > 0 ? Math.min(100, (frameIdx / totalFrames) * 100) : 0
  const curSec = frameIdx / Math.max(1, fpsIn)
  const totSec = totalFrames / Math.max(1, fpsIn)

  const fmtTime = (s: number) => {
    const mins = Math.floor(s / 60)
    const secs = s % 60
    return `${String(mins).padStart(2, '0')}:${secs.toFixed(1).padStart(4, '0')}`
  }

  return (
    <footer className="h-12 shrink-0 px-3 bg-obsidian-950/95 border-t border-slate-800/85 flex items-center gap-3 select-none">
      {/* Transport Controls */}
      <div className="flex items-center gap-1">
        <button
          disabled={isWebcam}
          onClick={() => onPlayback('step', { delta: -5 })}
          title="Step back 5 frames"
          className="h-8 w-8 rounded-lg bg-obsidian-850 hover:bg-obsidian-800 disabled:opacity-40 border border-slate-700/70 flex items-center justify-center text-slate-300"
        >
          <SkipBack className="w-3.5 h-3.5" />
        </button>

        <button
          onClick={() => onPlayback('toggle')}
          title="Play / Pause (Space)"
          className="h-8 w-10 rounded-lg bg-cyan-500/20 hover:bg-cyan-500/30 border border-cyan-400/50 flex items-center justify-center text-cyan-200 shadow-glowCyan"
        >
          {playing ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4 ml-0.5" />}
        </button>

        <button
          disabled={isWebcam}
          onClick={() => onPlayback('step', { delta: 1 })}
          title="Step forward 1 frame (Right Arrow)"
          className="h-8 w-8 rounded-lg bg-obsidian-850 hover:bg-obsidian-800 disabled:opacity-40 border border-slate-700/70 flex items-center justify-center text-slate-300"
        >
          <SkipForward className="w-3.5 h-3.5" />
        </button>

        <button
          disabled={isWebcam}
          onClick={() => onUpdateConfig({ loop_video: !loop })}
          title="Loop scenario playback"
          className={`h-8 w-8 rounded-lg border flex items-center justify-center transition-colors ${
            loop
              ? 'bg-cyan-500/15 border-cyan-400/40 text-cyan-300'
              : 'bg-obsidian-850 border-slate-700/70 text-slate-500'
          }`}
        >
          <Repeat className="w-3.5 h-3.5" />
        </button>
      </div>

      {/* Timeline Scrubber with Painted Critical Event Pins */}
      <div className="flex-1 flex flex-col justify-center">
        <div className="relative h-5 flex items-center">
          {/* Background track */}
          <div className="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-cyan-400 to-indigo-400 transition-[width] duration-75"
              style={{ width: `${isWebcam ? 100 : pct}%` }}
            />
          </div>

          {/* Critical ADAS Event Pins on Timeline */}
          {!isWebcam && totalFrames > 0 && (
            <div className="absolute inset-0 pointer-events-none">
              {events.map((ev, idx) => {
                const left = Math.min(99, Math.max(1, (ev.frame / totalFrames) * 100))
                const isCrit = ev.level === 'CRITICAL_AEB'
                return (
                  <button
                    key={`${ev.frame}-${idx}`}
                    onClick={() => onPlayback('seek', { frame: Math.max(0, ev.frame - 2) })}
                    title={`Frame ${ev.frame} (${ev.level}): ${ev.summary}`}
                    style={{ left: `${left}%` }}
                    className={`pointer-events-auto absolute top-1/2 -translate-x-1/2 -translate-y-1/2 w-2.5 h-3.5 rounded-sm border transition-transform hover:scale-125 z-20 ${
                      isCrit
                        ? 'bg-rose-500 border-rose-200 shadow-glowRed'
                        : 'bg-amber-400 border-amber-100'
                    }`}
                  />
                )
              })}
            </div>
          )}

          {/* Interactive Range Input */}
          {!isWebcam && totalFrames > 0 && (
            <input
              type="range"
              min={0}
              max={Math.max(1, totalFrames - 1)}
              value={Math.min(Math.max(0, totalFrames - 1), frameIdx)}
              onChange={(e) => onPlayback('seek', { frame: Number(e.target.value) })}
              className="absolute inset-0 w-full opacity-0 cursor-pointer z-10"
            />
          )}
        </div>
      </div>

      {/* Frame & Time Readout + Event Counter */}
      <div className="flex items-center gap-3 font-mono text-[11px] shrink-0">
        {events.length > 0 && (
          <div className="flex items-center gap-1 px-2 py-0.5 rounded bg-rose-500/15 border border-rose-500/40 text-rose-200 text-[10px]">
            <AlertTriangle className="w-3 h-3 text-rose-400" />
            <span>{events.length} Events</span>
          </div>
        )}
        <div className="text-slate-300 tabular-nums">
          {isWebcam ? (
            <span className="text-emerald-400">● LIVE STREAM · F{frameIdx}</span>
          ) : (
            <>
              <span className="text-cyan-300">{fmtTime(curSec)}</span>
              <span className="text-slate-500"> / {fmtTime(totSec)}</span>
              <span className="text-slate-500 ml-2">
                [{frameIdx}/{totalFrames}]
              </span>
            </>
          )}
        </div>
      </div>
    </footer>
  )
}
